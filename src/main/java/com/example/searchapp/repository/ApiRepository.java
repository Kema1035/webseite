package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Repository;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;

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
        return search("", "fuzzy", null);
    }

    @Override
    public List<Entry> search(String query) {
        return search(query, "fuzzy", null);
    }

    @Override
    public List<Entry> search(String query, String algorithm) {
        return search(query, algorithm, null);
    }

    @Override
    public List<Entry> search(String query, String algorithm, List<String> fields) {
        return webClient.get()
                .uri(uriBuilder -> {
                    uriBuilder
                            .path("/search")
                            .queryParam("q", query)
                            .queryParam("algorithm", algorithm);
                    // Add each field as a separate query param: fields=name&fields=organization
                    if (fields != null && !fields.isEmpty()) {
                        fields.forEach(f -> uriBuilder.queryParam("fields", f));
                    }
                    return uriBuilder.build();
                })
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

    private record EntryResponse(
            String id,
            String type,
            String name,
            String organization,
            String email,
            String description,
            double score
    ) {}
}