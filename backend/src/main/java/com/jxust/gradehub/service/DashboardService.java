package com.jxust.gradehub.service;

import com.jxust.gradehub.common.CommonDtos.ChartItem;
import com.jxust.gradehub.domain.CourseOffering;
import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.domain.Teacher;
import com.jxust.gradehub.dto.DashboardDtos;
import com.jxust.gradehub.dto.OfferingDtos;
import com.jxust.gradehub.repository.ClassGroupRepository;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.CourseRepository;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.repository.MajorRepository;
import com.jxust.gradehub.repository.StudentRepository;
import com.jxust.gradehub.repository.TeacherRepository;
import com.jxust.gradehub.security.AuthUser;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class DashboardService {

    private final StudentRepository studentRepository;
    private final TeacherRepository teacherRepository;
    private final MajorRepository majorRepository;
    private final ClassGroupRepository classGroupRepository;
    private final CourseRepository courseRepository;
    private final CourseOfferingRepository offeringRepository;
    private final EnrollmentRepository enrollmentRepository;
    private final OfferingService offeringService;
    private final TranscriptService transcriptService;
    private final AnalyticsService analyticsService;

    @Transactional(readOnly = true)
    public DashboardDtos.AdminDashboard adminDashboard() {
        List<Enrollment> published = analyticsService.allPublished();
        List<BigDecimal> finals = published.stream().map(Enrollment::getFinalScore).toList();
        long passed = finals.stream().filter(GradeCalculator::isPass).count();
        BigDecimal average = finals.isEmpty() ? null : GradeCalculator.average(finals);
        BigDecimal passRate = finals.isEmpty() ? null : GradeCalculator.ratio(passed, finals.size());

        List<ChartItem> studentsByMajor = majorRepository.findAllByOrderByCodeAsc().stream()
                .map(major -> new ChartItem(major.getName(),
                        BigDecimal.valueOf(studentRepository.countByClassGroupMajorId(major.getId()))))
                .toList();
        List<ChartItem> offeringStatus = List.of(
                new ChartItem("草稿", BigDecimal.valueOf(offeringRepository.countByGradeStatus(GradeStatus.DRAFT))),
                new ChartItem("待审核", BigDecimal.valueOf(offeringRepository.countByGradeStatus(GradeStatus.SUBMITTED))),
                new ChartItem("已发布", BigDecimal.valueOf(offeringRepository.countByGradeStatus(GradeStatus.PUBLISHED)))
        );
        List<OfferingDtos.OfferingView> recent = offeringRepository.findTop5ByOrderByCreatedAtDescIdDesc()
                .stream().map(offeringService::toView).toList();
        return new DashboardDtos.AdminDashboard(
                studentRepository.count(), teacherRepository.count(), majorRepository.count(),
                classGroupRepository.count(), courseRepository.count(), offeringRepository.count(),
                published.size(), offeringRepository.countByGradeStatus(GradeStatus.SUBMITTED),
                finals.size() - passed, average, passRate, studentsByMajor,
                analyticsService.distribution(published), offeringStatus, recent
        );
    }

    @Transactional(readOnly = true)
    public DashboardDtos.TeacherDashboard teacherDashboard(AuthUser principal) {
        Teacher teacher = teacherRepository.findByUserId(principal.id())
                .orElseThrow(() -> new com.jxust.gradehub.common.BusinessException("教师档案不存在"));
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingTeacherId(teacher.getId());
        List<Enrollment> graded = enrollments.stream()
                .filter(e -> e.getFinalScore() != null).toList();
        List<BigDecimal> finals = graded.stream().map(Enrollment::getFinalScore).toList();
        long passed = finals.stream().filter(GradeCalculator::isPass).count();
        BigDecimal average = finals.isEmpty() ? null : GradeCalculator.average(finals);
        BigDecimal passRate = finals.isEmpty() ? null : GradeCalculator.ratio(passed, finals.size());

        List<OfferingDtos.OfferingView> offerings = offeringService.listForTeacher(principal);
        int draft = 0;
        int submitted = 0;
        int publishedCount = 0;
        for (OfferingDtos.OfferingView offering : offerings) {
            if (offering.gradeStatus() == GradeStatus.DRAFT) {
                draft++;
            } else if (offering.gradeStatus() == GradeStatus.SUBMITTED) {
                submitted++;
            } else {
                publishedCount++;
            }
        }
        List<ChartItem> statusDistribution = List.of(
                new ChartItem("草稿", BigDecimal.valueOf(draft)),
                new ChartItem("已提交", BigDecimal.valueOf(submitted)),
                new ChartItem("已发布", BigDecimal.valueOf(publishedCount))
        );
        long studentCount = enrollments.stream().map(e -> e.getStudent().getId()).distinct().count();
        return new DashboardDtos.TeacherDashboard(
                offerings.size(), (int) studentCount, draft, submitted, publishedCount,
                graded.size(), enrollments.size() - graded.size(), average, passRate,
                offerings.stream().limit(5).toList(),
                analyticsService.distribution(graded), statusDistribution
        );
    }

    @Transactional(readOnly = true)
    public DashboardDtos.StudentDashboard studentDashboard(AuthUser principal) {
        List<Enrollment> enrollments = transcriptService.publishedEnrollments(principal.id());
        var analytics = analyticsService.studentAnalytics(principal.id());
        List<String> semesters = transcriptService.semestersOf(enrollments);
        return new DashboardDtos.StudentDashboard(
                transcriptService.profile(principal.id()),
                transcriptService.summarize(enrollments),
                analytics.gpaTrend(), analytics.gradeDistribution(),
                transcriptService.toRecords(enrollments).stream().limit(6).toList(), semesters
        );
    }
}
