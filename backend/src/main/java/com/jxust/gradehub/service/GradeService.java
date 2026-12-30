package com.jxust.gradehub.service;

import com.jxust.gradehub.common.BusinessException;
import com.jxust.gradehub.domain.CourseOffering;
import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import com.jxust.gradehub.dto.GradeDtos;
import com.jxust.gradehub.dto.OfferingDtos;
import com.jxust.gradehub.repository.CourseOfferingRepository;
import com.jxust.gradehub.repository.EnrollmentRepository;
import com.jxust.gradehub.security.AuthUser;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class GradeService {

    private final CourseOfferingRepository offeringRepository;
    private final EnrollmentRepository enrollmentRepository;
    private final OfferingService offeringService;

    @Transactional(readOnly = true)
    public GradeDtos.GradeSheet getSheet(Long offeringId) {
        CourseOffering offering = offeringRepository.findDetailed(offeringId)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        return buildSheet(offering);
    }

    @Transactional(readOnly = true)
    public GradeDtos.GradeSheet getTeacherSheet(AuthUser principal, Long offeringId) {
        CourseOffering offering = requireOwnedOffering(principal, offeringId);
        return buildSheet(offering);
    }

    @Transactional
    public GradeDtos.GradeSheet saveGrades(AuthUser principal, Long offeringId, GradeDtos.GradeSaveRequest request) {
        CourseOffering offering = requireOwnedOffering(principal, offeringId);
        if (offering.getGradeStatus() != GradeStatus.DRAFT) {
            throw new BusinessException("成绩已提交或已发布，不能再修改");
        }
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offeringId);
        Map<Long, Enrollment> byId = enrollments.stream()
                .collect(Collectors.toMap(Enrollment::getId, Function.identity()));
        for (GradeDtos.GradeItemRequest item : request.records()) {
            if (item.enrollmentId() == null) {
                throw new BusinessException("成绩记录缺少选课编号");
            }
            Enrollment enrollment = byId.get(item.enrollmentId());
            if (enrollment == null) {
                throw new BusinessException("成绩记录不属于当前教学班");
            }
            score(enrollment, offering, item.regularScore(), item.examScore(), item.remark());
        }
        enrollmentRepository.saveAll(enrollments);
        return buildSheet(offering);
    }

    @Transactional
    public GradeDtos.GradeSheet submitGrades(AuthUser principal, Long offeringId) {
        CourseOffering offering = requireOwnedOffering(principal, offeringId);
        if (offering.getGradeStatus() != GradeStatus.DRAFT) {
            throw new BusinessException("当前教学班不在成绩填报状态");
        }
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offeringId);
        ensureComplete(enrollments);
        offering.setGradeStatus(GradeStatus.SUBMITTED);
        return buildSheet(offering);
    }

    @Transactional
    public GradeDtos.GradeSheet publish(Long offeringId) {
        CourseOffering offering = offeringRepository.findDetailed(offeringId)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (offering.getGradeStatus() != GradeStatus.SUBMITTED) {
            throw new BusinessException("只有教师已提交的成绩才能发布");
        }
        ensureComplete(enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offeringId));
        offering.setGradeStatus(GradeStatus.PUBLISHED);
        return buildSheet(offering);
    }

    @Transactional
    public GradeDtos.GradeSheet reopen(Long offeringId) {
        CourseOffering offering = offeringRepository.findDetailed(offeringId)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (offering.getGradeStatus() == GradeStatus.DRAFT) {
            throw new BusinessException("当前教学班已处于填报状态");
        }
        offering.setGradeStatus(GradeStatus.DRAFT);
        return buildSheet(offering);
    }

    private CourseOffering requireOwnedOffering(AuthUser principal, Long offeringId) {
        CourseOffering offering = offeringRepository.findDetailed(offeringId)
                .orElseThrow(() -> new BusinessException("教学班不存在"));
        if (principal == null || offering.getTeacher().getUser() == null
                || !offering.getTeacher().getUser().getId().equals(principal.id())) {
            throw new BusinessException("只能操作本人授课的教学班");
        }
        return offering;
    }

    private static void score(Enrollment enrollment, CourseOffering offering,
                              BigDecimal regularScore, BigDecimal examScore, String remark) {
        BigDecimal regular = normalizeScore(regularScore);
        BigDecimal exam = normalizeScore(examScore);
        enrollment.setRegularScore(regular);
        enrollment.setExamScore(exam);
        enrollment.setRemark(remark == null || remark.isBlank() ? null : remark.trim());
        if (regular != null && exam != null) {
            BigDecimal finalScore = GradeCalculator.calculateFinal(regular, exam, offering.getRegularWeight());
            enrollment.setFinalScore(finalScore);
            enrollment.setGradePoint(GradeCalculator.gradePoint(finalScore));
            enrollment.setLetterGrade(GradeCalculator.letterGrade(finalScore));
        } else {
            enrollment.setFinalScore(null);
            enrollment.setGradePoint(null);
            enrollment.setLetterGrade(null);
        }
        enrollment.setUpdatedAt(LocalDateTime.now());
    }

    private static BigDecimal normalizeScore(BigDecimal score) {
        if (score == null) {
            return null;
        }
        if (score.compareTo(BigDecimal.ZERO) < 0 || score.compareTo(new BigDecimal("100")) > 0) {
            throw new BusinessException("成绩需在 0 到 100 之间");
        }
        return score.setScale(1, RoundingMode.HALF_UP);
    }

    private static void ensureComplete(List<Enrollment> enrollments) {
        if (enrollments.isEmpty()) {
            throw new BusinessException("当前教学班没有学生名单，无法提交成绩");
        }
        long missing = enrollments.stream()
                .filter(e -> e.getRegularScore() == null || e.getExamScore() == null)
                .count();
        if (missing > 0) {
            throw new BusinessException("还有 " + missing + " 名学生的成绩未录入完整");
        }
    }

    private GradeDtos.GradeSheet buildSheet(CourseOffering offering) {
        List<Enrollment> enrollments = enrollmentRepository.findByOfferingIdOrderByStudentStudentNoAsc(offering.getId());
        List<GradeDtos.GradeRow> rows = enrollments.stream().map(e -> {
            var student = e.getStudent();
            return new GradeDtos.GradeRow(
                    e.getId(), student.getId(), student.getStudentNo(), student.getUser().getRealName(),
                    student.getClassGroup().getName(), e.getRegularScore(), e.getExamScore(),
                    e.getFinalScore(), e.getGradePoint(), e.getLetterGrade(), e.getRemark()
            );
        }).toList();
        List<BigDecimal> finals = enrollments.stream().map(Enrollment::getFinalScore)
                .filter(java.util.Objects::nonNull).toList();
        int complete = (int) enrollments.stream()
                .filter(e -> e.getRegularScore() != null && e.getExamScore() != null).count();
        int graded = finals.size();
        int pass = (int) finals.stream().filter(GradeCalculator::isPass).count();
        BigDecimal average = finals.isEmpty() ? null : GradeCalculator.average(finals);
        BigDecimal highest = finals.stream().max(BigDecimal::compareTo).orElse(null);
        BigDecimal lowest = finals.stream().min(BigDecimal::compareTo).orElse(null);
        GradeDtos.GradeSummary summary = new GradeDtos.GradeSummary(
                enrollments.size(), complete, graded, enrollments.size() - graded,
                average, highest, lowest, pass, graded - pass, GradeCalculator.ratio(pass, graded)
        );
        OfferingDtos.OfferingView offeringView = offeringService.getView(offering.getId());
        return new GradeDtos.GradeSheet(offeringView, rows, summary);
    }
}
