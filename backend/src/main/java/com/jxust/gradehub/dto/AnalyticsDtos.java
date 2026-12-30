package com.jxust.gradehub.dto;

import com.jxust.gradehub.common.CommonDtos.ChartItem;

import java.math.BigDecimal;
import java.util.List;

public final class AnalyticsDtos {

    private AnalyticsDtos() {
    }

    public record CategoryStat(
            String name, int courseCount, BigDecimal credits, BigDecimal averageScore, BigDecimal gpa
    ) {
    }

    public record StudentAnalytics(
            TranscriptDtos.TranscriptSummary summary,
            List<ChartItem> gpaTrend,
            List<ChartItem> gradeDistribution,
            List<CategoryStat> categoryStats,
            List<TranscriptDtos.RecordView> topCourses,
            List<TranscriptDtos.RecordView> weakCourses
    ) {
    }

    public record CourseStat(
            Long courseId, String courseCode, String courseName, String category,
            int offeringCount, int recordCount, BigDecimal averageScore, BigDecimal passRate, int failCount
    ) {
    }

    public record MajorStat(
            Long majorId, String majorName, int studentCount, int recordCount,
            BigDecimal averageScore, BigDecimal passRate, BigDecimal gpa
    ) {
    }

    public record WarningStudent(
            Long studentId, String studentNo, String name, String className, String majorName,
            int failedCount, BigDecimal gpa, BigDecimal averageScore
    ) {
    }

    public record AdminAnalytics(
            List<ChartItem> scoreDistribution,
            List<ChartItem> gradePointDistribution,
            List<CourseStat> courseStats,
            List<MajorStat> majorStats,
            List<WarningStudent> warningStudents
    ) {
    }
}
