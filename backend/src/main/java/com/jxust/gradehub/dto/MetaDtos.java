package com.jxust.gradehub.dto;

import java.math.BigDecimal;
import java.util.List;

public final class MetaDtos {

    private MetaDtos() {
    }

    public record MajorOption(Long id, String code, String name, String college) {
    }

    public record ClassOption(Long id, String code, String name, Long majorId, String majorName, Integer gradeYear) {
    }

    public record TeacherOption(Long id, String teacherNo, String name, String title) {
    }

    public record CourseOption(Long id, String code, String name, String category, BigDecimal credits, Integer hours) {
    }

    public record OptionsResponse(
            List<MajorOption> majors,
            List<ClassOption> classes,
            List<TeacherOption> teachers,
            List<CourseOption> courses,
            List<String> semesters
    ) {
    }
}
