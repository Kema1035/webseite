package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import jakarta.annotation.PostConstruct;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Repository;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import java.util.stream.Collectors;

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
                if (parts.length < 6) continue;
                cache.add(new Entry(
                        parts[0].trim(),
                        parts[1].trim(),
                        parts[2].trim(),
                        parts[3].trim(),
                        parts[4].trim(),
                        parts[5].trim()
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
        return search(query, "", null);
    }

    @Override
    public List<Entry> search(String query, String algorithm) {
        return search(query, algorithm, null);
    }

    @Override
    public List<Entry> search(String query, String algorithm, List<String> fields) {
        String q = query.toLowerCase();

        // Determine which fields to search
        List<String> activeFields = (fields != null && !fields.isEmpty())
                ? fields
                : List.of("name", "organization", "description", "type");

        return cache.stream()
                .filter(e -> matchesFields(e, q, activeFields))
                .collect(Collectors.toList());
    }

    private boolean matchesFields(Entry e, String q, List<String> fields) {
        for (String field : fields) {
            String value = switch (field) {
                case "name"         -> e.getName();
                case "organization" -> e.getOrganization();
                case "description"  -> e.getDescription();
                case "type"         -> e.getType();
                default             -> "";
            };
            if (value != null && value.toLowerCase().contains(q)) return true;
        }
        return false;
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