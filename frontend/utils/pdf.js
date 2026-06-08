import { jsPDF } from "jspdf";

export function exportFeedbackPdf(interview, feedback) {
  const doc = new jsPDF();
  doc.setFontSize(16);
  doc.text(`InterviewMate AI - ${interview.role} Feedback`, 14, 20);
  doc.setFontSize(11);

  const lines = [
    `Overall Score: ${feedback.overallScore}`,
    `Technical Score: ${feedback.technicalScore}`,
    `Communication Score: ${feedback.communicationScore}`,
    `Confidence Score: ${feedback.confidenceScore}`,
    "",
    "Strengths:",
    ...(feedback.strengths || []).map((item) => `- ${item}`),
    "",
    "Weaknesses:",
    ...(feedback.weaknesses || []).map((item) => `- ${item}`),
    "",
    "Suggestions:",
    ...(feedback.suggestions || []).map((item) => `- ${item}`),
  ];

  doc.text(lines, 14, 30);
  doc.save(`${interview.role.replace(/\s+/g, "-").toLowerCase()}-feedback.pdf`);
}
