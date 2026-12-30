package com.jxust.gradehub.dto;

import com.jxust.gradehub.common.CommonDtos.ChartItem;

import java.math.BigDecimal;
import java.util.List;

public final class DashboardDtos {

    private DashboardDtos() {
    }

    public record AdminDashboard(
            long studentCount, long teacherCount, long majorCount, long classCount,
            long courseCount, long offeringCount, long publishedRecordCount,
            long pendingOfferingCount, long failCount, BigDecimal averageScore, BigDecimal passRate,
            List<ChartItem> studentsByMajor, List<ChartItem> gradeDistribution,
            List<ChartItem> offeringStatus, List<OfferingDtos.OfferingView> recentOfferings
    ) {
    }

    public record TeacherDashboard(
            int offeringCount, int studentCount, int draftCount, int submittedCount,
            int publishedCount, int gradedCount, int missingCount,
            BigDecimal averageScore, BigDecimal passRate,
            List<OfferingDtos.OfferingView> recentOfferings,
            List<ChartItem> scoreDistribution, List<ChartItem> statusDistribution
    ) {
    }

    public record StudentDashboard(
            TranscriptDtos.StudentProfile student, TranscriptDtos.TranscriptSummary summary,
            List<ChartItem> gpaTrend, List<ChartItem> gradeDistribution,
            List<TranscriptDtos.RecordView> recentRecords, List<String> semesters
    ) {
    }
}
