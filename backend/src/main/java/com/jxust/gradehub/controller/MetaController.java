package com.jxust.gradehub.controller;

import com.jxust.gradehub.dto.MetaDtos;
import com.jxust.gradehub.service.MetaService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/meta")
@RequiredArgsConstructor
public class MetaController {

    private final MetaService metaService;

    @GetMapping("/options")
    public MetaDtos.OptionsResponse options() {
        return metaService.options();
    }
}
