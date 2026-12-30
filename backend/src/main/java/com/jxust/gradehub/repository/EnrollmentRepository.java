package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.Enrollment;
import com.jxust.gradehub.domain.GradeStatus;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface EnrollmentRepository extends JpaRepository<Enrollment, Long> {
    @EntityGraph(attributePaths = {"student", "student.user", "offering", "offering.course"})
    List<Enrollment> findByOfferingIdOrderByStudentStudentNoAsc(Long offeringId);

    Optional<Enrollment> findByIdAndOfferingId(Long id, Long offeringId);

    boolean existsByStudentId(Long studentId);

    long countByOfferingId(Long offeringId);

    @EntityGraph(attributePaths = {"offering", "offering.course", "offering.teacher", "offering.teacher.user"})
    List<Enrollment> findByStudentIdAndOfferingGradeStatusOrderByOfferingSemesterDescOfferingIdAsc(Long studentId, GradeStatus gradeStatus);

    @EntityGraph(attributePaths = {"offering", "offering.course", "offering.teacher", "offering.teacher.user"})
    List<Enrollment> findByOfferingGradeStatus(GradeStatus gradeStatus);

    @EntityGraph(attributePaths = {"offering", "offering.course", "offering.classGroup", "offering.classGroup.major"})
    List<Enrollment> findByOfferingTeacherIdAndOfferingGradeStatus(Long teacherId, GradeStatus gradeStatus);

    @EntityGraph(attributePaths = {"offering", "offering.course", "offering.teacher", "offering.teacher.user",
            "offering.classGroup", "offering.classGroup.major", "student", "student.user", "student.classGroup",
            "student.classGroup.major"})
    List<Enrollment> findByOfferingGradeStatusAndFinalScoreIsNotNull(GradeStatus gradeStatus);

    @EntityGraph(attributePaths = {"offering", "offering.course", "offering.teacher", "offering.teacher.user",
            "offering.classGroup", "offering.classGroup.major", "student", "student.user", "student.classGroup"})
    List<Enrollment> findByOfferingTeacherId(Long teacherId);
}
