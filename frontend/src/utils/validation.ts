import { z } from "zod";
export const schema = z.object({
  file: z
    .instanceof(File, { error: "Choose your resume." })
    .refine(
      (f) => /\.(pdf|docx)$/i.test(f.name) && f.size > 0 && f.size <= 5242880,
      "Use a nonempty PDF or DOCX up to 5 MB.",
    ),
  description: z
    .string()
    .trim()
    .min(10, "Enter at least 10 characters.")
    .max(12000)
    .regex(/\w/, "Add the job requirements."),
  title: z.string().max(120),
  consent: z.boolean(),
});
