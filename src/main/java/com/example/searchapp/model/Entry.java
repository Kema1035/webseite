package com.example.searchapp.model;

public class Entry {

    private String id;
    private String type;
    private String name;
    private String organization;
    private String email;
    private String description;
    private double score;  // match score from Python API (0.0 – 1.0)

    // Constructor without score (used by CsvRepository)
    public Entry(String id, String type, String name,
                 String organization, String email,
                 String description) {
        this(id, type, name, organization, email,description, 0.0);
    }

    // Constructor with score (used by ApiRepository)
    public Entry(String id, String type, String name,
                 String organization, String email, String description, double score) {
        this.id = id;
        this.type = type;
        this.name = name;
        this.organization = organization;
        this.email = email;
        this.description = description;
        this.score = score;
    }

    public String getId()           { return id; }
    public String getType()         { return type; }
    public String getName()         { return name; }
    public String getOrganization() { return organization; }
    public String getEmail()        { return email; }
    public String getDescription()  { return description; }
    public double getScore()        { return score; }
}