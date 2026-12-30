package com.jxust.gradehub.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public final class MajorDtos {

    private MajorDtos() {
    }

    public record MajorRequest(
            @NotBlank(message = "专业代码不能为空") @Size(max = 20, message = "专业代码过长") String code,
            @NotBlank(message = "专业名称不能为空") @Size(max = 80, message = "专业名称过长") String name,
            @NotBlank(message = "所属学院不能为空") @Size(max = 100, message = "学院名称过长") String college,
            @NotBlank(message = "授予学位不能为空") @Size(max = 30, message = "学位名称过长") String degree,
            @NotNull(message = "学制不能为空") @Min(value = 2, message = "学制至少为 2 年")
            @Max(value = 8, message = "学制最多为 8 年") Integer duration,
            @Size(max = 500, message = "专业简介不能超过 500 字") String description
    ) {
    }

    public record MajorView(
            Long id, String code, String name, String college, String degree, Integer duration,
            String description, long classCount, long studentCount
    ) {
    }
}
