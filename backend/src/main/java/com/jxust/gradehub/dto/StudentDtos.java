package com.jxust.gradehub.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public final class StudentDtos {

    private StudentDtos() {
    }

    public record StudentCreateRequest(
            @NotBlank(message = "学号不能为空") @Size(max = 30, message = "学号过长") String studentNo,
            @NotBlank(message = "姓名不能为空") @Size(max = 50, message = "姓名过长") String realName,
            @NotBlank(message = "请选择性别") String gender,
            @NotNull(message = "请选择班级") Long classId,
            @NotNull(message = "请选择入学年份") @Min(value = 2000, message = "入学年份不合法")
            @Max(value = 2100, message = "入学年份不合法") Integer enrollmentYear,
            @Size(max = 30, message = "手机号过长") String phone,
            @Email(message = "邮箱格式不正确") @Size(max = 100, message = "邮箱过长") String email
    ) {
    }

    public record StudentUpdateRequest(
            @NotBlank(message = "姓名不能为空") @Size(max = 50, message = "姓名过长") String realName,
            @NotBlank(message = "请选择性别") String gender,
            @NotNull(message = "请选择班级") Long classId,
            @NotNull(message = "请选择入学年份") @Min(value = 2000, message = "入学年份不合法")
            @Max(value = 2100, message = "入学年份不合法") Integer enrollmentYear,
            @Size(max = 30, message = "手机号过长") String phone,
            @Email(message = "邮箱格式不正确") @Size(max = 100, message = "邮箱过长") String email,
            Boolean enabled
    ) {
    }

    public record StudentView(
            Long id, Long userId, String studentNo, String realName, String gender,
            Long classId, String className, Long majorId, String majorName, Integer gradeYear,
            Integer enrollmentYear, String phone, String email, String status, String username,
            Boolean enabled
    ) {
    }
}
