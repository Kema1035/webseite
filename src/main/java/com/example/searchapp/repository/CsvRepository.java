package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import jakarta.annotation.PostConstruct;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Repository;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

/**
 * CsvRepository — reads data.csv from resources.
 * Used as fallback when Python API is not running.
 * To activate: add @Primary here and remove it from ApiRepository.
 */
@Repository
public class CsvRepository implements EntryRepository {

    private final List<Entry> cache = new ArrayList<>();

    @PostConstruct
    public void loadData() {
        try {
            ClassPathResource resource = new ClassPathResource("data.csv");
            BufferedReader reader = new BufferedReader(
                    new InputStreamReader(resource.getInputStream())
            );

            reader.readLine(); // skip header
            String line;

            while ((line = reader.readLine()) != null) {
                String[] parts = parseCsvLine(line);
                if (parts.length < 7) continue;

                cache.add(new Entry(
                        parts[0].trim(),  // id
                        parts[1].trim(),  // type
                        parts[2].trim(),  // name
                        parts[3].trim(),  // organization
                        parts[4].trim(),  // email
                        parts[6].trim()   // description
                ));
            }

        } catch (Exception e) {
            throw new RuntimeException("Fehler beim Laden der CSV", e);
        }
    }

    @Override
    public List<Entry> findAll() {
        return cache;
    }

    @Override
    public List<Entry> search(String query) {
        return search(query, "");
    }

    @Override
    public List<Entry> search(String query, String algorithm) {
        // CsvRepository ignores algorithm — simple contains search
        String q = query.toLowerCase();
        return cache.stream()
                .filter(e ->
                        e.getName().toLowerCase().contains(q) ||
                                e.getOrganization().toLowerCase().contains(q) ||
                                e.getDescription().toLowerCase().contains(q) ||
                                e.getType().toLowerCase().contains(q)
                )
                .collect(Collectors.toList());
    }

    private String[] parseCsvLine(String line) {
        List<String> result = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;

        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == '"') {
                inQuotes = !inQuotes;
            } else if (c == ',' && !inQuotes) {
                result.add(current.toString());
                current = new StringBuilder();
            } else {
                current.append(c);
            }
        }
        result.add(current.toString());
        return result.toArray(new String[0]);
    }
}