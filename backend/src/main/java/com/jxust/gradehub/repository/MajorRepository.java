package com.jxust.gradehub.repository;

import com.jxust.gradehub.domain.Major;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface MajorRepository extends JpaRepository<Major, Long> {
    List<Major> findAllByOrderByCodeAsc();

    boolean existsByCodeAndIdNot(String code, Long id);

    boolean existsByCode(String code);

    boolean existsByNameAndIdNot(String name, Long id);

    boolean existsByName(String name);
}
