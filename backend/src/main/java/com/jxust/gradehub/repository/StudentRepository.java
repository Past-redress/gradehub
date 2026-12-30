package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.Student;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;

import java.util.List;
import java.util.Optional;

public interface StudentRepository extends JpaRepository<Student, Long>, JpaSpecificationExecutor<Student> {
    Optional<Student> findByUserId(Long userId);

    boolean existsByStudentNo(String studentNo);

    boolean existsByStudentNoAndIdNot(String studentNo, Long id);

    List<Student> findByClassGroupIdOrderByStudentNoAsc(Long classGroupId);

    long countByClassGroupId(Long classGroupId);

    long countByClassGroupMajorId(Long majorId);

    @EntityGraph(attributePaths = {"user", "classGroup", "classGroup.major"})
    List<Student> findAllByOrderByStudentNoAsc();
}
