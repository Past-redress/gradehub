package com.jxust.gradehub.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.time.LocalDate;

public final class TeacherDtos {

    private TeacherDtos() {
    }

    public record TeacherCreateRequest(
            @NotBlank(message = "工号不能为空") @Size(max = 30, message = "工号过长") String teacherNo,
            @NotBlank(message = "姓名不能为空") @Size(max = 50, message = "姓名过长") String realName,
            @NotBlank(message = "请选择性别") String gender,
            @NotBlank(message = "职称不能为空") @Size(max = 30, message = "职称过长") String title,
            @NotNull(message = "请选择所属专业") Long majorId,
            @Size(max = 30, message = "手机号过长") String phone,
            @Email(message = "邮箱格式不正确") @Size(max = 100, message = "邮箱过长") String email,
            LocalDate hireDate
    ) {
    }

    public record TeacherUpdateRequest(
            @NotBlank(message = "姓名不能为空") @Size(max = 50, message = "姓名过长") String realName,
            @NotBlank(message = "请选择性别") String gender,
            @NotBlank(message = "职称不能为空") @Size(max = 30, message = "职称过长") String title,
            @NotNull(message = "请选择所属专业") Long majorId,
            @Size(max = 30, message = "手机号过长") String phone,
            @Email(message = "邮箱格式不正确") @Size(max = 100, message = "邮箱过长") String email,
            LocalDate hireDate,
            Boolean enabled
    ) {
    }

    public record TeacherView(
            Long id, Long userId, String username, String teacherNo, String realName, String gender,
            String title, Long majorId, String majorName, String phone, String email,
            LocalDate hireDate, Boolean enabled
    ) {
    }
}
