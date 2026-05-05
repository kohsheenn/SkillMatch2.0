-- Seed survey questions and options used by SkillMatch
-- Run with: psql "$DATABASE_URL" -f backend/scripts/sql_schemas/survey_seed.sql

DO $$
DECLARE qid INT;
BEGIN

  -- Q1
  INSERT INTO survey_questions (question, category) VALUES
    ('Which programming languages are you comfortable with? (choose all that apply)', 'skills')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'C', 1), (qid, 'C++', 1), (qid, 'Java', 1), (qid, 'Python', 1), (qid, 'JavaScript', 1);

  -- Q2
  INSERT INTO survey_questions (question, category) VALUES
    ('Which technologies have you used? (choose all that apply)', 'skills')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Git/GitHub', 1), (qid, 'Docker', 1), (qid, 'Linux', 1), (qid, 'REST APIs', 1), (qid, 'Databases', 1), (qid, 'Cloud', 1);

  -- Q3
  INSERT INTO survey_questions (question, category) VALUES
    ('What type of work excites you most?', 'interest')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Building features', 1), (qid, 'Optimizing systems', 1), (qid, 'Analyzing data', 1), (qid, 'Designing scalable systems', 1);

  -- Q4
  INSERT INTO survey_questions (question, category) VALUES
    ('What kind of problems do you enjoy?', 'interest')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Logical/DSA problems', 1), (qid, 'Real-world applications', 1), (qid, 'Data-heavy problems', 1), (qid, 'System design', 1);

  -- Q5
  INSERT INTO survey_questions (question, category) VALUES
    ('What impact do you want to create?', 'interest')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Build scalable systems', 1), (qid, 'Improve UI/UX', 1), (qid, 'Work with data insights', 1), (qid, 'Ensure security', 1);

  -- Q6
  INSERT INTO survey_questions (question, category) VALUES
    ('What have you built before? (choose all that apply)', 'experience')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Static websites', 1), (qid, 'Full-stack apps', 1), (qid, 'APIs / Backend systems', 1), (qid, 'AI/ML projects', 1), (qid, 'None yet', 0);

  -- Q7
  INSERT INTO survey_questions (question, category) VALUES
    ('Which domain interests you most?', 'interest')
  RETURNING id INTO qid;
  INSERT INTO survey_options (question_id, option_text, score) VALUES
    (qid, 'Web Development', 1), (qid, 'AI / Machine Learning', 1), (qid, 'Cloud / DevOps', 1), (qid, 'Cybersecurity', 1), (qid, 'Data Engineering', 1);

END$$;

-- Optional: adjust sequences if you are inserting into an existing DB with custom ids
SELECT setval(pg_get_serial_sequence('survey_questions','id'), COALESCE(MAX(id),1)) FROM survey_questions;
SELECT setval(pg_get_serial_sequence('survey_options','id'), COALESCE(MAX(id),1)) FROM survey_options;
