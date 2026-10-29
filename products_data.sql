--
-- PostgreSQL database dump
--

\restrict fBdBROSIs47mH79h8RwLiNcX1CG5jGz00N08iSqT0xGnn7yGQZI6ykdbhqGmpH9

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
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.products (id, name, brand, price, skin_type, description, category, ingredients, image, stock) FROM stdin;
17	Ultra Sheer Dry-Touch Sunscreen SPF 50+	Neutrogena	649.00	Oily Skin	A sunscreen designed to provide broad-spectrum UV protection with a dry-touch finish. Intended for daytime use, following the application and reapplication instructions on the product packaging.	Sunscreen	UV Filters	neutrogena_ultra_sheer_spf50.png	15
18	Salicylic Acid 2% Serum	Minimalist	599.00	Oily Skin	A targeted facial serum designed for skin prone to excess oil and clogged pores. It can be used as part of a carefully planned skincare routine, following the product directions and avoiding excessive use of exfoliating products.	Serum	Salicylic Acid	minimalist_salicylic_serum.png	17
19	Oil-Free Facial Moisturizer	Neutrogena	499.00	Oily Skin	A lightweight facial moisturizer designed to provide everyday hydration without a heavy feel. It complements a routine for people who prefer lighter moisturizing products.	Moisturizer	Glycerin, Moisturizing Agents	neutrogena_oil_free_moisturizer.png	12
1	Salicylic Acid + LHA 2% Cleanser	Minimalist	269.00	Oily	A salicylic acid and LHA cleanser designed to help remove excess oil and unclog pores.	Cleanser	Salicylic Acid, LHA	minimalist_salicylic_cleanser.avif	25
2	Niacinamide 10% Face Serum	Minimalist	599.00	Oily	A niacinamide serum formulated to help improve the appearance of excess oil and uneven skin texture.	Serum	Niacinamide	minimalist_niacinamide_serum.avif	20
3	Vitamin B5 10% Moisturizer	Minimalist	349.00	Dry	A lightweight moisturizer formulated to hydrate the skin and support its moisture barrier.	Moisturizer	Vitamin B5 (Panthenol)	minimalist_b5_moisturizer.avif	20
4	Ultra Sheer SPF 50+ Sunscreen	Neutrogena	649.00	Normal	A sunscreen formulated to help protect skin against UVA and UVB rays. Follow the packaging instructions.	Sunscreen	See product packaging for the complete ingredient list.	neutrogena_ultra_sheer_spf50.jpeg	20
5	Gentle Skin Cleanser	Cetaphil	413.00	Dry	A gentle facial cleanser designed to cleanse skin without excessively stripping its natural moisture. Check the packaging for usage instructions.	Cleanser	See product packaging for the complete ingredient list.	cetaphil_gentle_cleanser.jpeg	20
6	Oily Skin Cleanser	Cetaphil	674.00	Oily	A facial cleanser designed for oily skin. Check the product packaging for the complete ingredients and usage instructions.	Cleanser	See product packaging for the complete ingredient list.	cetaphil_oily_cleanser.jpeg	20
7	Oil-Free Acne Wash	Neutrogena	769.00	Oily	A facial cleanser marketed for acne-prone skin. Check the packaging for active ingredients and directions for use.	Cleanser	See product packaging for the complete ingredient list.	neutrogena_oil_free_acne_wash.jpeg	20
8	Hydro Boost Water Gel	Neutrogena	750.00	Normal	A lightweight gel moisturizer designed to hydrate skin. Check the packaging for the exact variant and full ingredient list.	Moisturizer	See product packaging for the complete ingredient list.	neutrogena_hydro_boost_gel.jpeg	20
9	Moisturising Lotion	Cetaphil	399.00	Dry Skin	A moisturising lotion designed to hydrate skin and help maintain its moisture barrier. Follow the product packaging for usage instructions.	Moisturizer	See product packaging for the complete ingredient list.	cetaphil_moisturising_lotion.jpeg	20
10	Vitamin C 10% Face Serum	Minimalist	649.00	Normal Skin	A lightweight brightening serum designed to improve the appearance of dull skin and uneven skin tone. Formulated for a simple skincare routine, it helps skin look fresher and more radiant. Introduce gradually and use sunscreen during the day.	Serum	Vitamin C, Hyaluronic Acid	minimalist_vitamin_c_serum.png	20
11	Hyaluronic Acid 2% Serum	Minimalist	549.00	Dry Skin	A hydrating facial serum designed to help attract and retain moisture, leaving skin feeling softer and more supple. Suitable for a hydration-focused skincare routine, especially when followed by a moisturizer.	Serum	Hyaluronic Acid, Glycerin	minimalist_hyaluronic_serum.png	20
12	Moisturizing Cream	Cetaphil	499.00	Dry Skin	A rich moisturizing cream designed to provide lasting hydration and help support the skin's moisture barrier. Its creamy texture makes it a useful option for a skincare routine focused on relieving dryness.	Moisturizer	Glycerin, Emollients	cetaphil_moisturizing_cream.png	20
14	Sepicalm 3% Moisturizer	Minimalist	349.00	Combination	A lightweight facial moisturizer designed to hydrate skin without an overly heavy feel. It can be included in a simple daily routine for skin that needs balanced moisture.	Moisturizer	Sepicalm, Moisturizing Agents	minimalist_sepicalm_moisturizer.png	25
15	SPF 50 Sunscreen	Minimalist	449.00	Oily Skin	A daily sunscreen designed to help protect skin against UV exposure. Suitable for a daytime skincare routine, with reapplication following the product's directions.	Sunscreen	UV Filters, Moisturizing Agents	minimalist_spf50_sunscreen.png	20
16	Gentle Foaming Cleanser	Cetaphil	449.00	Normal Skin	A foaming facial cleanser designed to remove dirt, excess oil, and everyday impurities. Its easy-to-use format makes it a practical addition to a daily cleansing routine.	Cleanser	Cleansing Agents, Glycerin	cetaphil_gentle_foaming_cleanser.png	20
20	Ceramide Moisturizer	Minimalist	399.00	Dry Skin	A nourishing moisturizer designed to support the skin's moisture barrier and help reduce the feeling of dryness. Suitable for a routine focused on hydration and maintaining comfortable skin.	Moisturizer	Ceramides, Moisturizing Agents	minimalist_ceramide_moisturizer.png	12
13	Hydro Boost Water Gel Cleanser	Neutrogena	399.00	Normal Skin	A daily facial cleanser designed to remove everyday impurities while leaving skin feeling clean and comfortable. A suitable catalogue option for users who prefer a cleanser as part of a hydration-focused routine.	Cleanser	Glycerin, Cleansing Agents	neutrogena_hydro_boost_cleanser.png	20
\.


--
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.products_id_seq', 20, true);


--
-- PostgreSQL database dump complete
--

\unrestrict fBdBROSIs47mH79h8RwLiNcX1CG5jGz00N08iSqT0xGnn7yGQZI6ykdbhqGmpH9

