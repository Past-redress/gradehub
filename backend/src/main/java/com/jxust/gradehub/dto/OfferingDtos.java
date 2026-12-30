package com.jxust.gradehub.dto;

import com.jxust.gradehub.domain.GradeStatus;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.time.LocalDateTime;

public final class OfferingDtos {

    private OfferingDtos() {
    }

    public record OfferingCreateRequest(
            @NotNull(message = "请选择课程") Long courseId,
            @NotNull(message = "请选择授课教师") Long teacherId,
            @NotNull(message = "请选择授课班级") Long classId,
            @NotBlank(message = "请选择学期") @Size(max = 20, message = "学期格式不正确") String semester,
            @Size(max = 80, message = "上课时间过长") String schedule,
            @Size(max = 80, message = "上课地点过长") String location,
            @NotNull(message = "容量不能为空") @Min(value = 1, message = "容量至少为 1")
            @Max(value = 500, message = "容量不能超过 500") Integer capacity,
            @NotNull(message = "平时成绩比例不能为空")
            @DecimalMin(value = "0.0", message = "平时成绩比例不能小于 0")
            @DecimalMax(value = "1.0", message = "平时成绩比例不能大于 1") BigDecimal regularWeight
    ) {
    }

    public record OfferingUpdateRequest(
            @NotNull(message = "请选择授课教师") Long teacherId,
            @Size(max = 80, message = "上课时间过长") String schedule,
            @Size(max = 80, message = "上课地点过长") String location,
            @NotNull(message = "容量不能为空") @Min(value = 1, message = "容量至少为 1")
            @Max(value = 500, message = "容量不能超过 500") Integer capacity,
            @NotNull(message = "平时成绩比例不能为空")
            @DecimalMin(value = "0.0", message = "平时成绩比例不能小于 0")
            @DecimalMax(value = "1.0", message = "平时成绩比例不能大于 1") BigDecimal regularWeight
    ) {
    }

    public record OfferingView(
            Long id, Long courseId, String courseCode, String courseName, String category,
            BigDecimal credits, Integer hours, Long teacherId, String teacherNo, String teacherName,
            Long classId, String className, String majorName, String semester, String schedule,
            String location, Integer capacity, BigDecimal regularWeight, GradeStatus gradeStatus,
            int enrollmentCount, int gradedCount, BigDecimal averageScore, BigDecimal passRate,
            LocalDateTime createdAt
    ) {
    }

    public record SyncResult(int added, int total) {
    }
}
