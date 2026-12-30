package com.jxust.gradehub.security;

import com.jxust.gradehub.domain.Role;
import com.jxust.gradehub.domain.User;

public record AuthUser(Long id, String username, String realName, Role role) {

    public static AuthUser from(User user) {
        return new AuthUser(user.getId(), user.getUsername(), user.getRealName(), user.getRole());
    }
}
