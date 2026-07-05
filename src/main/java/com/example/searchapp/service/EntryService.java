package com.example.searchapp.service;

import com.example.searchapp.model.Entry;
import com.example.searchapp.repository.EntryRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class EntryService {

    private final EntryRepository repository;

    public EntryService(EntryRepository repository) {
        this.repository = repository;
    }

    public List<Entry> getAll() {
        return repository.findAll();
    }

    public Entry getById(String id) {
        return repository.findAll()
                .stream()
                .filter(e -> e.getId().equals(id))
                .findFirst()
                .orElse(null);
    }

    public List<Entry> search(String query) {
        return repository.search(query);
    }

    public List<Entry> search(String query, String algorithm) {
        return repository.search(query, algorithm, null);
    }

    public List<Entry> search(String query, String algorithm, List<String> fields) {
        return repository.search(query, algorithm, fields);
    }
}