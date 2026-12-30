package com.jxust.gradehub.dto;

import java.math.BigDecimal;
import java.util.List;

public final class TranscriptDtos {

    private TranscriptDtos() {
    }

    public record StudentProfile(
            String name, String studentNo, String className, String majorName,
            Integer gradeYear, Integer enrollmentYear
    ) {
    }

    public record TranscriptSummary(
            BigDecimal gpa, BigDecimal averageScore, BigDecimal creditsEarned, BigDecimal totalCredits,
            int courseCount, int failedCount, BigDecimal passRate
    ) {
    }

    public record RecordView(
            Long id, String courseCode, String courseName, String category, BigDecimal credits,
            String semester, String teacherName, BigDecimal regularScore, BigDecimal examScore,
            BigDecimal finalScore, BigDecimal gradePoint, String letterGrade, String remark
    ) {
    }

    public record Transcript(
            StudentProfile student, TranscriptSummary summary, List<String> semesters, List<RecordView> records
    ) {
    }
}
