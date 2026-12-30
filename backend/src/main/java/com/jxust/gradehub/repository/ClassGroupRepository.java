package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.ClassGroup;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ClassGroupRepository extends JpaRepository<ClassGroup, Long> {
    @EntityGraph(attributePaths = {"major", "advisor"})
    List<ClassGroup> findAllByOrderByGradeYearDescCodeAsc();

    boolean existsByCodeAndIdNot(String code, Long id);

    boolean existsByCode(String code);

    boolean existsByMajorId(Long majorId);

    boolean existsByAdvisorId(Long advisorId);

    long countByMajorId(Long majorId);
}
