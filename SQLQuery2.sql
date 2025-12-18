USE QABotDB;
CREATE TABLE SourceImages (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    FilePath NVARCHAR(MAX),
    Processed BIT DEFAULT 0 
);
CREATE TABLE KnowledgeBase (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Label NVARCHAR(50),       
    AspectRatio FLOAT,        
    Density FLOAT,            
    NormalizedMatrix VARCHAR(25) 
);

ALTER TABLE KnowledgeBase ADD AvgBrightness FLOAT DEFAULT 0;


SELECT * FROM SourceImages
SELECT * FROM KnowledgeBase
DROP TABLE KnowledgeBase
DROP TABLE SourceImages