package com.jxust.gradehub.service;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class GradeCalculatorTest {

    @Test
    void finalScoreUsesThirtySeventyWeightsAndOneDecimal() {
        assertEquals(new BigDecimal("87.0"), GradeCalculator.calculateFinal(new BigDecimal("80"), new BigDecimal("90")));
        assertEquals(new BigDecimal("61.3"), GradeCalculator.calculateFinal(new BigDecimal("61.2"), new BigDecimal("61.3")));
        assertNull(GradeCalculator.calculateFinal(null, new BigDecimal("80")));
    }

    @Test
    void gradePointIsLinearBetweenSixtyAndOneHundred() {
        assertEquals(new BigDecimal("0.00"), GradeCalculator.gradePoint(new BigDecimal("59.9")));
        assertEquals(new BigDecimal("1.00"), GradeCalculator.gradePoint(new BigDecimal("60.0")));
        assertEquals(new BigDecimal("1.10"), GradeCalculator.gradePoint(new BigDecimal("61.0")));
        assertEquals(new BigDecimal("1.15"), GradeCalculator.gradePoint(new BigDecimal("61.5")));
        assertEquals(new BigDecimal("2.00"), GradeCalculator.gradePoint(new BigDecimal("70.0")));
        assertEquals(new BigDecimal("5.00"), GradeCalculator.gradePoint(new BigDecimal("100.0")));
    }

    @Test
    void gradePointRoundsHalfUpToTwoDecimalsAndIsCapped() {
        assertEquals(new BigDecimal("1.16"), GradeCalculator.gradePoint(new BigDecimal("61.55")));
        assertEquals(new BigDecimal("5.00"), GradeCalculator.gradePoint(new BigDecimal("102.0")));
    }

    @Test
    void helperValuesStayConsistentWithNewScale() {
        assertTrue(GradeCalculator.isPass(new BigDecimal("60.0")));
        assertEquals(new BigDecimal("3.5"), GradeCalculator.average(java.util.List.of(
                new BigDecimal("3.0"), new BigDecimal("4.0"))));
        assertEquals("A", GradeCalculator.letterGrade(new BigDecimal("90.0")));
        assertEquals("F", GradeCalculator.letterGrade(new BigDecimal("59.9")));
    }
}
