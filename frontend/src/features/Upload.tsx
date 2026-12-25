import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery } from "@tanstack/react-query";
import { UploadCloud, ArrowRight } from "lucide-react";
import { request } from "../services/api";
import { Button } from "../components/ui/button";
import { schema } from "../utils/validation";
export function Upload({ run }: { run: (d: FormData) => void }) {
  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors },
  } = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: { description: "", title: "", consent: false },
  });
  const health = useQuery({
    queryKey: ["health"],
    queryFn: async () => (await request("health")).json(),
  });
  const preview = useMutation({
    mutationFn: async (file: File) => {
      const d = new FormData();
      d.set("file", file);
      return (await (await request("resume/parse", d)).json()).text as string;
    },
  });
  function pick(f?: File) {
    if (!f) return;
    setValue("file", f, { shouldValidate: true });
    preview.reset();
    if (schema.shape.file.safeParse(f).success) preview.mutate(f);
  }
  return (
    <form
      className="wrap py-12"
      onSubmit={handleSubmit((v) => {
        const d = new FormData();
        Object.entries(v).forEach(([k, x]) =>
          d.set(k, x instanceof File ? x : String(x)),
        );
        run(d);
      })}
    >
      <h1>Analyze your resume</h1>
      <p>
        Use a text-based document and the full job posting for best results.
      </p>
      <div className="grid md:grid-cols-2 gap-6 my-7">
        <section className="panel">
          <h2>1. Resume</h2>
          <p>Temporarily processed on this server for preview.</p>
          <label
            className="drop"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              pick(e.dataTransfer.files[0]);
            }}
          >
            <UploadCloud size={34} />
            {watch("file")?.name || "Drop a file or browse"}
            <small>PDF or DOCX · 5 MB maximum</small>
            <input
              className="sr-only"
              type="file"
              accept=".pdf,.docx"
              onChange={(e) => pick(e.target.files?.[0])}
            />
          </label>
          {preview.isPending && <p role="status">Reading document…</p>}
          {preview.error && <p role="alert">{preview.error.message}</p>}
          {preview.data && (
            <details open>
              <summary>Extracted text</summary>
              <pre>{preview.data}</pre>
            </details>
          )}
        </section>
        <section className="panel">
          <h2>2. Target role</h2>
          <label>
            Job title (optional)
            <input
              {...register("title")}
              maxLength={120}
              placeholder="Frontend Engineer"
            />
          </label>
          <label>
            Job description
            <textarea
              {...register("description")}
              rows={9}
              maxLength={12000}
              placeholder="Paste the responsibilities and qualifications…"
            />
          </label>
          <p className="text-right text-sm">
            {watch("description").length} / 12,000
          </p>
        </section>
      </div>
      {health.data?.live ? (
        <label>
          <input type="checkbox" {...register("consent")} /> I agree to send
          skill labels and checklist results to the configured third-party AI
          provider for coaching. It may retain this data.
        </label>
      ) : (
        <p>Includes example coaching. No external AI processing.</p>
      )}
      {Object.values(errors).map((e) => (
        <p role="alert" key={e.message}>
          {e.message}
        </p>
      ))}
      <Button className="mt-5" disabled={preview.isPending || preview.isError}>
        Analyze resume <ArrowRight size={18} />
      </Button>
    </form>
  );
}
