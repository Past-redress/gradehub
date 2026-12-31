package com.jxust.gradehub.service;

import com.jxust.gradehub.common.CommonDtos.ChartItem;
import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.dto.AnalyticsDtos;
import com.jxust.gradehub.dto.TranscriptDtos;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AnalyticsService {

    private static final List<String> BANDS = List.of("优秀", "良好", "中等", "及格", "不及格");
    private static final List<PointBand> POINT_BANDS = List.of(
            new PointBand("4.5–5.0", new BigDecimal("4.50"), new BigDecimal("5.00"), true),
            new PointBand("4.0–4.4", new BigDecimal("4.00"), new BigDecimal("4.50"), false),
            new PointBand("3.5–3.9", new BigDecimal("3.50"), new BigDecimal("4.00"), false),
            new PointBand("3.0–3.4", new BigDecimal("3.00"), new BigDecimal("3.50"), false),
            new PointBand("2.5–2.9", new BigDecimal("2.50"), new BigDecimal("3.00"), false),
            new PointBand("2.0–2.4", new BigDecimal("2.00"), new BigDecimal("2.50"), false),
            new PointBand("1.5–1.9", new BigDecimal("1.50"), new BigDecimal("2.00"), false),
            new PointBand("1.0–1.4", new BigDecimal("1.00"), new BigDecimal("1.50"), false),
            new PointBand("0.5–0.9", new BigDecimal("0.50"), new BigDecimal("1.00"), false),
            new PointBand("0.0–0.4", new BigDecimal("0.00"), new BigDecimal("0.50"), false)
    );

    private final EnrollmentRepository enrollmentRepository;
    private final StudentRepository studentRepository;
    private final TranscriptService transcriptService;

    @Transactional(readOnly = true)
    public List<Enrollment> allPublished() {
        return enrollmentRepository.findByOfferingGradeStatusAndFinalScoreIsNotNull(GradeStatus.PUBLISHED);
    }

    @Transactional(readOnly = true)
    public AnalyticsDtos.StudentAnalytics studentAnalytics(Long userId) {
        List<Enrollment> enrollments = transcriptService.publishedEnrollments(userId);
        List<TranscriptDtos.RecordView> records = transcriptService.toRecords(enrollments);
        Map<String, List<Enrollment>> bySemester = enrollments.stream()
                .collect(Collectors.groupingBy(e -> e.getOffering().getSemester(), LinkedHashMap::new,
                        Collectors.toList()));
        List<ChartItem> trend = bySemester.entrySet().stream()
                .sorted(Map.Entry.comparingByKey())
                .map(entry -> new ChartItem(entry.getKey(),
                        transcriptService.summarize(entry.getValue()).gpa()))
                .toList();
        Map<String, List<Enrollment>> byCategory = enrollments.stream().collect(Collectors.groupingBy(
                e -> e.getOffering().getCourse().getCategory(), LinkedHashMap::new, Collectors.toList()));
        List<AnalyticsDtos.CategoryStat> categoryStats = byCategory.entrySet().stream()
                .map(entry -> new AnalyticsDtos.CategoryStat(
                        entry.getKey(),
                        (int) entry.getValue().stream().map(e -> e.getOffering().getCourse().getId())
                                .distinct().count(),
                        credits(entry.getValue()),
                        average(entry.getValue()),
                        gpa(entry.getValue())
                )).toList();
        List<TranscriptDtos.RecordView> topCourses = records.stream()
                .sorted(Comparator.comparing(TranscriptDtos.RecordView::finalScore).reversed())
                .limit(5).toList();
        List<TranscriptDtos.RecordView> weakCourses = records.stream()
                .sorted(Comparator.comparing(TranscriptDtos.RecordView::finalScore))
                .limit(5).toList();
        return new AnalyticsDtos.StudentAnalytics(
                transcriptService.summarize(enrollments), trend, distribution(enrollments),
                categoryStats, topCourses, weakCourses
        );
    }

    @Transactional(readOnly = true)
    public AnalyticsDtos.AdminAnalytics adminAnalytics() {
        List<Enrollment> records = allPublished();
        Map<Long, List<Enrollment>> byCourse = records.stream().collect(Collectors.groupingBy(
                e -> e.getOffering().getCourse().getId(), LinkedHashMap::new, Collectors.toList()));
        List<AnalyticsDtos.CourseStat> courseStats = byCourse.values().stream()
                .map(list -> {
                    var course = list.get(0).getOffering().getCourse();
                    int recordCount = list.size();
                    int failed = (int) list.stream().filter(e -> !GradeCalculator.isPass(e.getFinalScore())).count();
                    return new AnalyticsDtos.CourseStat(
                            course.getId(), course.getCode(), course.getName(), course.getCategory(),
                            (int) list.stream().map(e -> e.getOffering().getId()).distinct().count(),
                            recordCount, average(list), GradeCalculator.ratio(recordCount - failed, recordCount), failed
                    );
                })
                .sorted(Comparator.comparing(AnalyticsDtos.CourseStat::courseCode))
                .toList();

        Map<Long, List<Enrollment>> byMajor = records.stream().collect(Collectors.groupingBy(
                e -> e.getOffering().getClassGroup().getMajor().getId(), LinkedHashMap::new, Collectors.toList()));
        List<AnalyticsDtos.MajorStat> majorStats = byMajor.values().stream()
                .map(list -> {
                    var major = list.get(0).getOffering().getClassGroup().getMajor();
                    int recordCount = list.size();
                    long passed = list.stream().filter(e -> GradeCalculator.isPass(e.getFinalScore())).count();
                    return new AnalyticsDtos.MajorStat(
                            major.getId(), major.getName(),
                            (int) studentRepository.countByClassGroupMajorId(major.getId()),
                            recordCount, average(list), GradeCalculator.ratio(passed, recordCount), gpa(list)
                    );
                })
                .sorted(Comparator.comparing(AnalyticsDtos.MajorStat::majorName))
                .toList();

        Map<Long, List<Enrollment>> byStudent = records.stream().collect(Collectors.groupingBy(
                e -> e.getStudent().getId(), LinkedHashMap::new, Collectors.toList()));
        List<AnalyticsDtos.WarningStudent> warnings = new ArrayList<>();
        for (List<Enrollment> list : byStudent.values()) {
            int failed = (int) list.stream().filter(e -> !GradeCalculator.isPass(e.getFinalScore())).count();
            BigDecimal studentGpa = gpa(list);
            if (failed == 0 && studentGpa.compareTo(new BigDecimal("2.0")) >= 0) {
                continue;
            }
            var student = list.get(0).getStudent();
            warnings.add(new AnalyticsDtos.WarningStudent(
                    student.getId(), student.getStudentNo(), student.getUser().getRealName(),
                    student.getClassGroup().getName(), student.getClassGroup().getMajor().getName(),
                    failed, studentGpa, average(list)
            ));
        }
        warnings.sort(Comparator.comparingInt(AnalyticsDtos.WarningStudent::failedCount).reversed()
                .thenComparing(AnalyticsDtos.WarningStudent::gpa));
        return new AnalyticsDtos.AdminAnalytics(
                distribution(records), pointDistribution(records), courseStats, majorStats, warnings
        );
    }

    public List<ChartItem> distribution(List<Enrollment> enrollments) {
        Map<String, Long> counts = new LinkedHashMap<>();
        for (String band : BANDS) {
            counts.put(band, 0L);
        }
        for (Enrollment enrollment : enrollments) {
            counts.merge(GradeCalculator.scoreBand(enrollment.getFinalScore()), 1L, Long::sum);
        }
        return counts.entrySet().stream()
                .map(e -> new ChartItem(e.getKey(), BigDecimal.valueOf(e.getValue())))
                .toList();
    }

    public List<ChartItem> pointDistribution(List<Enrollment> enrollments) {
        Map<String, Long> counts = new LinkedHashMap<>();
        for (PointBand band : POINT_BANDS) {
            counts.put(band.label(), 0L);
        }
        for (Enrollment enrollment : enrollments) {
            BigDecimal point = enrollment.getGradePoint();
            if (point == null) {
                continue;
            }
            for (PointBand band : POINT_BANDS) {
                if (band.contains(point)) {
                    counts.merge(band.label(), 1L, Long::sum);
                    break;
                }
            }
        }
        return counts.entrySet().stream()
                .map(e -> new ChartItem(e.getKey(), BigDecimal.valueOf(e.getValue())))
                .toList();
    }

    private record PointBand(String label, BigDecimal lower, BigDecimal upper, boolean includeUpper) {
        private boolean contains(BigDecimal value) {
            return value.compareTo(lower) >= 0
                    && (includeUpper ? value.compareTo(upper) <= 0 : value.compareTo(upper) < 0);
        }
    }

    private BigDecimal average(List<Enrollment> list) {
        List<BigDecimal> finals = list.stream().map(Enrollment::getFinalScore).toList();
        return GradeCalculator.average(finals);
    }

    private BigDecimal credits(List<Enrollment> list) {
        BigDecimal sum = list.stream().map(e -> e.getOffering().getCourse().getCredits())
                .reduce(BigDecimal.ZERO, BigDecimal::add);
        return sum.setScale(1, RoundingMode.HALF_UP);
    }

    private BigDecimal gpa(List<Enrollment> list) {
        BigDecimal creditsSum = BigDecimal.ZERO;
        BigDecimal weighted = BigDecimal.ZERO;
        for (Enrollment enrollment : list) {
            BigDecimal credits = enrollment.getOffering().getCourse().getCredits();
            BigDecimal point = enrollment.getGradePoint() == null ? BigDecimal.ZERO : enrollment.getGradePoint();
            creditsSum = creditsSum.add(credits);
            weighted = weighted.add(point.multiply(credits));
        }
        if (creditsSum.compareTo(BigDecimal.ZERO) == 0) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        return weighted.divide(creditsSum, 2, RoundingMode.HALF_UP);
    }
}
