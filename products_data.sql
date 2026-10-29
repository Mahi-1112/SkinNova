--
-- PostgreSQL database dump
--

\restrict NRFBoCNbgQgwBV8Hp1J2vrFhP6eIhXDagQJZuglMZdP6syopZv4eQQQgOk8mAFM

-- Dumped from database version 18.4
-- Dumped by pg_dump version 18.4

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
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.products (id, name, brand, price, skin_type, description, category, ingredients, image, stock) FROM stdin;
1	Salicylic Acid + LHA 2% Cleanser	Minimalist	269.00	Oily	A salicylic acid and LHA cleanser designed to help remove excess oil and unclog pores.	Cleanser	Salicylic Acid, LHA	minimalist_salicylic_cleanser.avif	25
2	Niacinamide 10% Face Serum	Minimalist	599.00	Oily	A niacinamide serum formulated to help improve the appearance of excess oil and uneven skin texture.	Serum	Niacinamide	minimalist_niacinamide_serum.avif	20
3	Vitamin B5 10% Moisturizer	Minimalist	349.00	Dry	A lightweight moisturizer formulated to hydrate the skin and support its moisture barrier.	Moisturizer	Vitamin B5 (Panthenol)	minimalist_b5_moisturizer.avif	20
6	Oily Skin Cleanser	Cetaphil	674.00	Oily	A facial cleanser designed for oily skin. Check the product packaging for the complete ingredients and usage instructions.	Cleanser	See product packaging for the complete ingredient list.	cetaphil_oily_cleanser.jpeg	20
9	Moisturising Lotion	Cetaphil	399.00	Dry	A moisturising lotion designed to hydrate skin and help maintain its moisture barrier. Follow the product packaging for usage instructions.	Moisturizer	See product packaging for the complete ingredient list.	cetaphil_moisturising_lotion.jpeg	20
8	Hydro Boost Water Gel	Neutrogena	750.00	Normal	A lightweight gel moisturizer designed to hydrate skin. Check the packaging for the exact variant and full ingredient list.	Moisturizer	See product packaging for the complete ingredient list.	neutrogena_hydro_boost_gel.jpeg	20
4	Ultra Sheer SPF 50+ Sunscreen	Neutrogena	649.00	Normal	A sunscreen formulated to help protect skin against UVA and UVB rays. Follow the product packaging for application instructions.	Sunscreen	See product packaging for the complete ingredient list.	neutrogena_ultra_sheer_spf50.jpeg	20
7	Oil-Free Acne Wash	Neutrogena	769.00	Oily	A facial cleanser marketed for acne-prone skin. Check the product packaging for active ingredients and directions for use.	Cleanser	See product packaging for the complete ingredient list.	neutrogena_oil_free_acne_wash.jpeg	20
5	Gentle Skin Cleanser	Cetaphil	413.00	Dry	A gentle facial cleanser designed to cleanse skin without excessively stripping its natural moisture. Check the product packaging for usage instructions.	Cleanser	See product packaging for the complete ingredient list.	cetaphil_gentle_cleanser.jpeg	20
\.


--
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.products_id_seq', 11, true);


--
-- PostgreSQL database dump complete
--

\unrestrict NRFBoCNbgQgwBV8Hp1J2vrFhP6eIhXDagQJZuglMZdP6syopZv4eQQQgOk8mAFM

