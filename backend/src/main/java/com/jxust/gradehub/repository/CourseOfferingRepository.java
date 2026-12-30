package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.CourseOffering;
import com.jxust.gradehub.domain.GradeStatus;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface CourseOfferingRepository extends JpaRepository<CourseOffering, Long>, JpaSpecificationExecutor<CourseOffering> {
    @EntityGraph(attributePaths = {"course", "teacher", "teacher.user", "classGroup", "classGroup.major"})
    @Query("select o from CourseOffering o where o.id = :id")
    Optional<CourseOffering> findDetailed(@Param("id") Long id);

    @EntityGraph(attributePaths = {"course", "teacher", "teacher.user", "classGroup", "classGroup.major"})
    List<CourseOffering> findByTeacherUserIdOrderBySemesterDescIdDesc(Long userId);

    @EntityGraph(attributePaths = {"course", "teacher", "teacher.user", "classGroup", "classGroup.major"})
    List<CourseOffering> findTop5ByOrderByCreatedAtDescIdDesc();

    boolean existsByTeacherId(Long teacherId);

    boolean existsByCourseId(Long courseId);

    boolean existsByClassGroupId(Long classGroupId);

    boolean existsByCourseIdAndClassGroupIdAndSemester(Long courseId, Long classGroupId, String semester);

    long countByGradeStatus(GradeStatus gradeStatus);

    List<CourseOffering> findByGradeStatus(GradeStatus gradeStatus);

    @Query("select distinct o.semester from CourseOffering o order by o.semester desc")
    List<String> findDistinctSemesters();
}
