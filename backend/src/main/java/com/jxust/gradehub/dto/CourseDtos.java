package com.jxust.gradehub.dto;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;

public final class CourseDtos {

    private CourseDtos() {
    }

    public record CourseRequest(
            @NotBlank(message = "课程代码不能为空") @Size(max = 30, message = "课程代码过长") String code,
            @NotBlank(message = "课程名称不能为空") @Size(max = 100, message = "课程名称过长") String name,
            @NotBlank(message = "请选择课程性质") String category,
            @NotNull(message = "学分不能为空") @DecimalMin(value = "0.5", message = "学分至少为 0.5")
            @DecimalMax(value = "10.0", message = "学分不能超过 10") BigDecimal credits,
            @NotNull(message = "学时不能为空") @Min(value = 8, message = "学时至少为 8")
            @Max(value = 200, message = "学时不能超过 200") Integer hours,
            @NotBlank(message = "开课学院不能为空") @Size(max = 100, message = "学院名称过长") String college,
            @Size(max = 500, message = "课程简介不能超过 500 字") String description
    ) {
    }

    public record CourseView(
            Long id, String code, String name, String category, BigDecimal credits, Integer hours,
            String college, String description
    ) {
    }
}
