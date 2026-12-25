import { useMutation } from "@tanstack/react-query";
import { analyze } from "../services/api";
export function useAnalysis(go: (s: string) => void) {
  return useMutation({
    mutationFn: async (data: FormData | null) => {
      if (!data) {
        data = new FormData();
        const [pdf, jd] = await Promise.all(
          ["resume.pdf", "job-description.txt"].map((p) =>
            fetch("/sample-" + p),
          ),
        );
        data.set("file", await pdf.blob(), "sample.pdf");
        data.set("description", await jd.text());
      }
      return analyze(data);
    },
    onSuccess: () => go("dashboard"),
  });
}
