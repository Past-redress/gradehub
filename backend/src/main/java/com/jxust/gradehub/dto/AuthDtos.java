package com.jxust.gradehub.dto;

import com.jxust.gradehub.domain.Role;
import com.jxust.gradehub.domain.User;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public final class AuthDtos {

    private AuthDtos() {
    }

    public record LoginRequest(
            @NotBlank(message = "请输入用户名") String username,
            @NotBlank(message = "请输入密码") String password
    ) {
    }

    public record UserInfo(Long id, String username, String realName, Role role, String email, String phone) {
        public static UserInfo from(User user) {
            return new UserInfo(user.getId(), user.getUsername(), user.getRealName(), user.getRole(),
                    user.getEmail(), user.getPhone());
        }
    }

    public record LoginResponse(String token, UserInfo user) {
    }

    public record ChangePasswordRequest(
            @NotBlank(message = "请输入原密码") String oldPassword,
            @NotBlank(message = "请输入新密码")
            @Size(min = 6, max = 50, message = "新密码长度需为 6-50 位") String newPassword
    ) {
    }
}
