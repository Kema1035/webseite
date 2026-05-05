package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import java.util.List;

/**
 * Abstraction layer for data source.
 * CsvRepository  — reads local CSV (Phase 1, no Python needed)
 * ApiRepository  — calls Python scoring API (Phase 2, @Primary)
 *
 * To switch: move @Primary annotation between the two implementations.
 */
public interface EntryRepository {
    List<Entry> findAll();
    List<Entry> search(String query);
    List<Entry> search(String query, String algorithm);
}