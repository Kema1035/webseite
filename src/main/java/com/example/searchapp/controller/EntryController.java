package com.example.searchapp.controller;

import com.example.searchapp.model.Entry;
import com.example.searchapp.service.EntryService;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/entries")
@CrossOrigin
public class EntryController {

    private final EntryService service;

    public EntryController(EntryService service) {
        this.service = service;
    }

    @GetMapping
    public List<Entry> getAll() {
        return service.getAll();
    }

    @GetMapping("/{id}")
    public Entry getById(@PathVariable String id) {
        return service.getById(id);
    }

    @GetMapping("/search")
    public List<Entry> search(
            @RequestParam String q,
            @RequestParam(defaultValue = "fuzzy") String algorithm,
            @RequestParam(required = false) List<String> fields
    ) {
        return service.search(q, algorithm, fields);
    }
}