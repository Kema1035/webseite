package com.example.searchapp.repository;

import com.example.searchapp.model.Entry;
import java.util.List;

public interface EntryRepository {
    List<Entry> findAll();
    List<Entry> search(String query);
    List<Entry> search(String query, String algorithm);
    List<Entry> search(String query, String algorithm, List<String> fields);
}