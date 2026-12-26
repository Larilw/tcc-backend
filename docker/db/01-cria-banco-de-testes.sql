-- Executado pela imagem do Postgres só na primeira inicialização do volume.
-- Cria o banco usado pelos testes (TEST_DATABASE_URL), separado do banco de desenvolvimento.
CREATE DATABASE tcc_test;
\connect tcc_test
CREATE EXTENSION IF NOT EXISTS postgis;
