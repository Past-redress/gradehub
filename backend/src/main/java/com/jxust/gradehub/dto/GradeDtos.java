package com.jxust.gradehub.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.util.List;

public final class GradeDtos {

    private GradeDtos() {
    }

    public record GradeItemRequest(
            Long enrollmentId,
            @DecimalMin(value = "0", message = "平时成绩不能小于 0")
            @DecimalMax(value = "100", message = "平时成绩不能大于 100") BigDecimal regularScore,
            @DecimalMin(value = "0", message = "期末成绩不能小于 0")
            @DecimalMax(value = "100", message = "期末成绩不能大于 100") BigDecimal examScore,
            @Size(max = 255, message = "备注不能超过 255 字") String remark
    ) {
    }

    public record GradeSaveRequest(
            @NotEmpty(message = "成绩记录不能为空") List<@Valid GradeItemRequest> records
    ) {
    }

    public record GradeRow(
            Long enrollmentId, Long studentId, String studentNo, String studentName, String className,
            BigDecimal regularScore, BigDecimal examScore, BigDecimal finalScore,
            BigDecimal gradePoint, String letterGrade, String remark
    ) {
    }

    public record GradeSummary(
            int total, int complete, int graded, int missing,
            BigDecimal averageScore, BigDecimal highestScore, BigDecimal lowestScore,
            int passCount, int failCount, BigDecimal passRate
    ) {
    }

    public record GradeSheet(OfferingDtos.OfferingView offering, List<GradeRow> rows, GradeSummary summary) {
    }
}
