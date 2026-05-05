package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Repository;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;

/**
 * ApiRepository — calls the Python scoring API instead of reading CSV directly.
 * Annotated with @Primary so Spring uses this bean over CsvRepository.
 * To switch back to CSV: remove @Primary from here and add it to CsvRepository.
 */
@Primary
@Repository
public class ApiRepository implements EntryRepository {

    private final WebClient webClient;

    public ApiRepository(WebClient.Builder builder) {
        this.webClient = builder
                .baseUrl("http://localhost:8000")
                .build();
    }

    @Override
    public List<Entry> findAll() {
        return search("", "fuzzy");
    }

    @Override
    public List<Entry> search(String query) {
        return search(query, "fuzzy");
    }

    @Override
    public List<Entry> search(String query, String algorithm) {
        return webClient.get()
                .uri(uriBuilder -> uriBuilder
                        .path("/search")
                        .queryParam("q", query)
                        .queryParam("algorithm", algorithm)
                        .build())
                .retrieve()
                .bodyToFlux(EntryResponse.class)
                .map(r -> new Entry(
                        r.id(),
                        r.type(),
                        r.name(),
                        r.organization(),
                        r.email(),
                        r.description(),
                        r.score()
                ))
                .collectList()
                .block();
    }

    /** Internal record matching Python API response JSON */
    private record EntryResponse(
            String id,
            String type,
            String name,
            String organization,
            String email,
            String city,
            String description,
            double score
    ) {}
}