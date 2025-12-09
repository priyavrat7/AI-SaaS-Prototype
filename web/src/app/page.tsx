/**
 * This file implements the main page of the Company vertical slice web app.
 *
 * - Provides a React (Next.js) client-side UI to:
 *   1. Collect experiment input (operator, component ratios, temperature, notes) via a form.
 *   2. POST this data to the FastAPI backend `/experiments` endpoint to create a new experiment.
 *   3. Immediately POST the same payload to `/experiments/{id}/suggestions` to trigger an AI process suggestion.
 *   4. Display both the experiment response and AI-generated suggestion to the user.
 *
 * - Demonstrates the minimum end-to-end workflow expected for the MVP.
 * - Uses environment variable `NEXT_PUBLIC_API_BASE_URL` for backend targeting (defaults to localhost for demos).
 * - Emphasizes code clarity and ease of onboarding for future engineers/interns.
 */
// The `.tsx` extension is used for TypeScript React files. 
// It enables writing React components in TypeScript, supporting JSX syntax with type safety.
// In Next.js and React projects, `.tsx` files allow you to build UI components with the benefits of both React and TypeScript.

'use client';

import { ChangeEvent, FormEvent, useMemo, useState } from "react";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

type ExperimentPayload = {
  operator: string;
  component_a_ratio: string;
  component_b_ratio: string;
  temperature_c: string;
  notes: string;
};

type ExperimentResponse = {
  id: number;
  operator: string;
  component_a_ratio: number;
  component_b_ratio: number;
  temperature_c: number;
  notes?: string | null;
  created_at: string;
};

type SuggestionResponse = {
  suggestion_id: number;
  recommendation: string;
  confidence: number;
  model: string;
  latency_ms: number;
};

const initialPayload: ExperimentPayload = {
  operator: "Dr. Lane",
  component_a_ratio: "0.6",
  component_b_ratio: "0.4",
  temperature_c: "25",
  notes: "Baseline mix",
};

function toNumber(value: string): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

export default function Home() {
  const [form, setForm] = useState<ExperimentPayload>(initialPayload);
  const [experiment, setExperiment] = useState<ExperimentResponse | null>(null);
  const [suggestion, setSuggestion] = useState<SuggestionResponse | null>(null);
  const [status, setStatus] = useState<"idle" | "saving" | "suggesting">("idle");
  const [error, setError] = useState<string | null>(null);

  const isSubmitting = status !== "idle";

  const payloadReady = useMemo(
    () => ({
      operator: form.operator.trim(),
      component_a_ratio: toNumber(form.component_a_ratio),
      component_b_ratio: toNumber(form.component_b_ratio),
      temperature_c: toNumber(form.temperature_c),
      notes: form.notes.trim() || undefined,
    }),
    [form],
  );

  const handleChange = (
    event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
  ) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setStatus("saving");
    setError(null);
    setSuggestion(null);

    try {
      const experimentRes = await fetch(`${API_BASE_URL}/experiments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payloadReady),
      });

      if (!experimentRes.ok) {
        throw new Error(
          `Failed to create experiment (${experimentRes.status})`,
        );
      }

      const experimentJson =
        (await experimentRes.json()) as ExperimentResponse;
      setExperiment(experimentJson);

      setStatus("suggesting");
      const suggestionRes = await fetch(
        `${API_BASE_URL}/experiments/${experimentJson.id}/suggestions`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payloadReady),
        },
      );

      if (!suggestionRes.ok) {
        throw new Error(
          `Failed to fetch suggestion (${suggestionRes.status})`,
        );
      }

      const suggestionJson =
        (await suggestionRes.json()) as SuggestionResponse;
      setSuggestion(suggestionJson);
      setStatus("idle");
    } catch (err) {
      console.error(err);
      setError(
        err instanceof Error ? err.message : "Unexpected error occurred",
      );
      setStatus("idle");
    }
  };

  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col gap-8 bg-white px-4 py-12 text-slate-900 sm:px-8">
      <header>
        <p className="text-xs font-semibold uppercase tracking-wide text-emerald-600">
          Mixing guidance slice
        </p>
        <h1 className="mt-2 text-3xl font-semibold text-slate-950">
          Capture an experiment → get a model recommendation
        </h1>
        <p className="mt-3 max-w-2xl text-sm text-slate-600">
          The page talks to the FastAPI backend at{" "}
          <code className="rounded bg-slate-100 px-1 py-0.5 text-xs text-slate-800">
            {API_BASE_URL}
          </code>{" "}
          and walks through the same flow we validated via Postman.
        </p>
      </header>

      <section className="grid gap-6 lg:grid-cols-[2fr,1.2fr]">
        <form
          onSubmit={handleSubmit}
          className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        >
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-900">
              Experiment snapshot
            </h2>
            <span className="text-xs uppercase tracking-wide text-slate-500">
              Step 1/2
            </span>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <label className="text-sm font-medium text-slate-700">
              Operator
              <input
                name="operator"
                value={form.operator}
                onChange={handleChange}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200"
                placeholder="Dr. Lane"
                required
              />
            </label>

            <label className="text-sm font-medium text-slate-700">
              Temperature (°C)
              <input
                name="temperature_c"
                value={form.temperature_c}
                onChange={handleChange}
                type="number"
                step="0.1"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200"
                placeholder="25"
                required
              />
            </label>

            <label className="text-sm font-medium text-slate-700">
              Component A ratio
              <input
                name="component_a_ratio"
                value={form.component_a_ratio}
                onChange={handleChange}
                type="number"
                step="0.01"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200"
                placeholder="0.6"
                required
              />
            </label>

            <label className="text-sm font-medium text-slate-700">
              Component B ratio
              <input
                name="component_b_ratio"
                value={form.component_b_ratio}
                onChange={handleChange}
                type="number"
                step="0.01"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200"
                placeholder="0.4"
                required
              />
            </label>
          </div>

          <label className="text-sm font-medium text-slate-700">
            Notes
            <textarea
              name="notes"
              value={form.notes}
              onChange={handleChange}
              rows={4}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200"
              placeholder="Baseline mix"
            />
          </label>

          {error && (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <button
              type="submit"
              disabled={isSubmitting}
              className="inline-flex items-center justify-center rounded-full bg-emerald-600 px-6 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-emerald-400"
            >
              {status === "saving" && "Saving experiment…"}
              {status === "suggesting" && "Getting AI suggestion…"}
              {status === "idle" && "Generate suggestion"}
            </button>
            <p className="text-xs text-slate-500">
              We reuse the same payload for the suggestion call to keep the flow
              transparent for demos.
            </p>
          </div>
        </form>

        <aside className="space-y-4 rounded-2xl border border-slate-200 bg-slate-50 p-6 text-sm text-slate-700">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Step 2/2
            </div>
            <h2 className="text-lg font-semibold text-slate-900">
              Result stream
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Shows the raw JSON from both FastAPI endpoints so reviewers can
              verify the vertical slice without opening Postman.
            </p>
          </div>

          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-slate-900">
              Experiment record
            </h3>
            <pre className="max-h-48 overflow-auto rounded-xl bg-white p-3 text-xs text-slate-800 shadow-inner">
              {experiment
                ? JSON.stringify(experiment, null, 2)
                : "Submit the form to create an experiment."}
            </pre>
          </div>

          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-slate-900">
              AI suggestion
            </h3>
            <pre className="max-h-48 overflow-auto rounded-xl bg-white p-3 text-xs text-slate-800 shadow-inner">
              {suggestion
                ? JSON.stringify(suggestion, null, 2)
                : "The LangChain mock responds right after the experiment saves."}
            </pre>
            {suggestion && (
              <p className="text-xs text-slate-500">
                Latency: {suggestion.latency_ms}ms • Confidence{" "}
                {(suggestion.confidence * 100).toFixed(1)}% • Model{" "}
                {suggestion.model}
              </p>
            )}
          </div>
        </aside>
      </section>
    </main>
  );
}
