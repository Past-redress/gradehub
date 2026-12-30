package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.Teacher;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface TeacherRepository extends JpaRepository<Teacher, Long> {
    @EntityGraph(attributePaths = {"major", "user"})
    List<Teacher> findAllByOrderByTeacherNoAsc();

    Optional<Teacher> findByUserId(Long userId);

    boolean existsByTeacherNoAndIdNot(String teacherNo, Long id);

    boolean existsByTeacherNo(String teacherNo);

    boolean existsByMajorId(Long majorId);
}
