package com.jxust.gradehub.common;

import java.math.BigDecimal;

public final class CommonDtos {

    private CommonDtos() {
    }

    public record ChartItem(String name, BigDecimal value) {
    }

    public record Message(String message) {
    }
}
