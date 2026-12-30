package com.jxust.gradehub.service;

import java.math.BigDecimal;
import java.math.RoundingMode;

public final class GradeCalculator {

    private static final BigDecimal PASS_SCORE = new BigDecimal("60");
    private static final BigDecimal ONE = BigDecimal.ONE;

    private GradeCalculator() {
    }

    public static BigDecimal calculateFinal(BigDecimal regularScore, BigDecimal examScore, BigDecimal regularWeight) {
        if (regularScore == null || examScore == null) {
            return null;
        }
        BigDecimal weight = regularWeight == null ? new BigDecimal("0.40") : regularWeight;
        return regularScore.multiply(weight)
                .add(examScore.multiply(ONE.subtract(weight)))
                .setScale(1, RoundingMode.HALF_UP);
    }

    public static BigDecimal gradePoint(BigDecimal finalScore) {
        if (finalScore == null) {
            return null;
        }
        double score = finalScore.doubleValue();
        double point;
        if (score >= 90) {
            point = 4.0;
        } else if (score >= 85) {
            point = 3.7;
        } else if (score >= 82) {
            point = 3.3;
        } else if (score >= 78) {
            point = 3.0;
        } else if (score >= 75) {
            point = 2.7;
        } else if (score >= 72) {
            point = 2.3;
        } else if (score >= 68) {
            point = 2.0;
        } else if (score >= 64) {
            point = 1.5;
        } else if (score >= 60) {
            point = 1.0;
        } else {
            point = 0.0;
        }
        return BigDecimal.valueOf(point).setScale(2, RoundingMode.HALF_UP);
    }

    public static String letterGrade(BigDecimal finalScore) {
        if (finalScore == null) {
            return null;
        }
        double score = finalScore.doubleValue();
        if (score >= 90) {
            return "A";
        } else if (score >= 85) {
            return "A-";
        } else if (score >= 82) {
            return "B+";
        } else if (score >= 78) {
            return "B";
        } else if (score >= 75) {
            return "B-";
        } else if (score >= 72) {
            return "C+";
        } else if (score >= 68) {
            return "C";
        } else if (score >= 64) {
            return "C-";
        } else if (score >= 60) {
            return "D";
        }
        return "F";
    }

    public static String scoreBand(BigDecimal score) {
        if (score == null) {
            return "未录入";
        }
        double value = score.doubleValue();
        if (value >= 90) {
            return "优秀";
        } else if (value >= 80) {
            return "良好";
        } else if (value >= 70) {
            return "中等";
        } else if (value >= 60) {
            return "及格";
        }
        return "不及格";
    }

    public static BigDecimal average(java.util.Collection<BigDecimal> values) {
        if (values == null || values.isEmpty()) {
            return BigDecimal.ZERO.setScale(1, RoundingMode.HALF_UP);
        }
        BigDecimal sum = values.stream().reduce(BigDecimal.ZERO, BigDecimal::add);
        return sum.divide(BigDecimal.valueOf(values.size()), 1, RoundingMode.HALF_UP);
    }

    public static BigDecimal ratio(long numerator, long denominator) {
        if (denominator == 0) {
            return BigDecimal.ZERO.setScale(1, RoundingMode.HALF_UP);
        }
        return BigDecimal.valueOf(numerator)
                .multiply(new BigDecimal("100"))
                .divide(BigDecimal.valueOf(denominator), 1, RoundingMode.HALF_UP);
    }

    public static boolean isPass(BigDecimal finalScore) {
        return finalScore != null && finalScore.compareTo(PASS_SCORE) >= 0;
    }
}
