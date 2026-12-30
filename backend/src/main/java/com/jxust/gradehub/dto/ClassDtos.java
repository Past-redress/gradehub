package com.jxust.gradehub.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public final class ClassDtos {

    private ClassDtos() {
    }

    public record ClassRequest(
            @NotBlank(message = "班级代码不能为空") @Size(max = 30, message = "班级代码过长") String code,
            @NotBlank(message = "班级名称不能为空") @Size(max = 80, message = "班级名称过长") String name,
            @NotNull(message = "请选择所属专业") Long majorId,
            @NotNull(message = "请选择年级") @Min(value = 2000, message = "年级不合法")
            @Max(value = 2100, message = "年级不合法") Integer gradeYear,
            Long advisorId
    ) {
    }

    public record ClassView(
            Long id, String code, String name, Long majorId, String majorName, Integer gradeYear,
            Long advisorId, String advisorName, long studentCount
    ) {
    }
}
