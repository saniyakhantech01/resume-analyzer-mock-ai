export const labels = {
  requiredSkills: "Required skills",
  preferredSkills: "Preferred skills",
  keywordCoverage: "Keyword coverage",
  experienceAlignment: "Experience alignment",
  textSimilarity: "Text similarity",
};
type Metric = keyof typeof labels;
export type Analysis = {
  analysisId: string;
  overallScore: number;
  scoreBreakdown: Record<Metric, number | null>;
  matchedSkills: string[];
  missingRequiredSkills: string[];
  missingPreferredSkills: string[];
  uncertainSkills: string[];
  strengths: string[];
  improvementAreas: string[];
  recommendations: string[];
  summary: string;
  resumeSuggestions: { original: string; suggested: string }[];
  formattingChecks: { label: string; passed: boolean }[];
  learningRoadmap: string[];
  interviewTopics: string[];
  mode: "example" | "live";
  evidence: { category: Metric; weight: number; detail: string }[];
  warnings: string[];
  experience: string[];
  job: {
    title: string | null;
    required: string[];
    preferred: string[];
    other: string[];
    education: string[];
    responsibilities: string[];
    softSkills: string[];
    keywords: string[];
    years: number | null;
  };
};
