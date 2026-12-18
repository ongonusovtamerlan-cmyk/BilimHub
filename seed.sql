--
-- PostgreSQL database dump
--

\restrict 8ef5KEhQ9qVXphKy3mSYWT71uCqwfKbJjLUExrvBQbDRMHG5AEbNTNkBeIM0pa8

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: subjects; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.subjects VALUES (4, 'Python', 'Программирование на Python');
INSERT INTO public.subjects VALUES (8, 'Базы данных', 'Изучение SQL и PostgreSQL');


--
-- Name: subjects_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.subjects_id_seq', 11, true);


--
-- PostgreSQL database dump complete
--

\unrestrict 8ef5KEhQ9qVXphKy3mSYWT71uCqwfKbJjLUExrvBQbDRMHG5AEbNTNkBeIM0pa8

