CREATE TABLE Splits (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE MuscleGroups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE Exercises (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    split_id INTEGER,
    muscle_group_id INTEGER,
    FOREIGN KEY (split_id) REFERENCES Splits(id),
    FOREIGN KEY (muscle_group_id) REFERENCES MuscleGroups(id)
);

CREATE TABLE Lifts (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    exercise_id INTEGER,
    weight REAL,
    reps INTEGER,
    FOREIGN KEY (exercise_id) REFERENCES Exercises(id)
);

INSERT INTO Splits (name) VALUES
    ('Push'), ('Pull'), ('Legs');

INSERT INTO MuscleGroups(name) VALUES
    ('Chest'), ('Shoulders'), ('Triceps'), ('Back'), ('Biceps'), ('Quads'), ('Calves');

INSERT INTO Exercises(name, split_id, muscle_group_id) VALUES
    ('Bench Press', 1, 1),
    ('Overhead Press', 1, 2),
    ('Tricep Pushdown', 1, 3),
    ('Barbell Row', 2, 4),
    ('Pull-up', 2, 4),
    ('Bicep Curl', 2, 5),
    ('Squat', 3, 6),
    ('Calf raise', 3, 7);

INSERT INTO Lifts(date, exercise_id, weight, reps) VALUES
    ('2026-10-27', 1, 135, 8),
    ('2026-10-27', 2, 85, 8),
    ('2026-10-27', 3, 50, 12),

    ('2026-10-28', 4, 125, 8),
    ('2026-10-28', 5, 0, 8),
    ('2026-10-28', 6, 25, 10),

    ('2026-10-29', 7, 250, 8),
    ('2026-10-29', 8, 180, 12),

    ('2026-10-30', 1, 140, 8),
    ('2026-10-30', 2, 90, 8),

    ('2026-10-31', 4, 130, 7),
    ('2026-10-31', 6, 30, 8),

    ('2026-11-01', 7, 260, 9),
    ('2026-11-01', 8, 185, 12);


CREATE INDEX idx_exercises_split_name ON Exercises(split_id, name);

CREATE INDEX idx_lifts_exercise_date ON Lifts(exercise_id, date);

CREATE INDEX idx_lifts_date ON Lifts(date);
