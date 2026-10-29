--
-- PostgreSQL database dump
--

\restrict 0x67WErHO8PtMnJ7Sus3pHcvlDJiAo9erUHGJ4U5bbYj3oXlL8KhqAn4cKXoYHl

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO postgres;

--
-- Name: allergies; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.allergies (
    id integer NOT NULL,
    name character varying(100) NOT NULL
);


ALTER TABLE public.allergies OWNER TO postgres;

--
-- Name: allergies_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.allergies_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.allergies_id_seq OWNER TO postgres;

--
-- Name: allergies_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.allergies_id_seq OWNED BY public.allergies.id;


--
-- Name: cart; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cart (
    id integer NOT NULL,
    product_id integer NOT NULL,
    quantity integer DEFAULT 1 NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    user_id integer
);


ALTER TABLE public.cart OWNER TO postgres;

--
-- Name: cart_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.cart_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.cart_id_seq OWNER TO postgres;

--
-- Name: cart_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.cart_id_seq OWNED BY public.cart.id;


--
-- Name: order_items; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.order_items (
    id integer NOT NULL,
    order_id integer NOT NULL,
    product_id integer NOT NULL,
    quantity integer DEFAULT 1 NOT NULL,
    price numeric(10,2) NOT NULL
);


ALTER TABLE public.order_items OWNER TO postgres;

--
-- Name: order_items_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.order_items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.order_items_id_seq OWNER TO postgres;

--
-- Name: order_items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.order_items_id_seq OWNED BY public.order_items.id;


--
-- Name: orders; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.orders (
    id integer NOT NULL,
    user_id integer NOT NULL,
    total_amount numeric(10,2) NOT NULL,
    status character varying(50) DEFAULT 'Pending'::character varying,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.orders OWNER TO postgres;

--
-- Name: orders_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.orders_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.orders_id_seq OWNER TO postgres;

--
-- Name: orders_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.orders_id_seq OWNED BY public.orders.id;


--
-- Name: products; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.products (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    brand character varying(100),
    price numeric(10,2),
    skin_type character varying(50),
    description text,
    category character varying(100),
    ingredients text,
    image character varying(255),
    stock integer DEFAULT 0
);


ALTER TABLE public.products OWNER TO postgres;

--
-- Name: products_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.products_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.products_id_seq OWNER TO postgres;

--
-- Name: products_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.products_id_seq OWNED BY public.products.id;


--
-- Name: skin_assessments; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.skin_assessments (
    id integer NOT NULL,
    user_id integer NOT NULL,
    skin_type character varying(50) NOT NULL,
    dry_score integer DEFAULT 0 NOT NULL,
    oily_score integer DEFAULT 0 NOT NULL,
    normal_score integer DEFAULT 0 NOT NULL,
    combination_score integer DEFAULT 0 NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.skin_assessments OWNER TO postgres;

--
-- Name: skin_assessments_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.skin_assessments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.skin_assessments_id_seq OWNER TO postgres;

--
-- Name: skin_assessments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.skin_assessments_id_seq OWNED BY public.skin_assessments.id;


--
-- Name: user_allergies; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_allergies (
    user_id integer NOT NULL,
    allergy_id integer NOT NULL
);


ALTER TABLE public.user_allergies OWNER TO postgres;

--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(100) NOT NULL,
    email character varying(120) NOT NULL,
    password character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    role character varying(20) DEFAULT 'customer'::character varying
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: wishlist; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.wishlist (
    id integer NOT NULL,
    user_id integer NOT NULL,
    product_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.wishlist OWNER TO postgres;

--
-- Name: wishlist_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.wishlist_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.wishlist_id_seq OWNER TO postgres;

--
-- Name: wishlist_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.wishlist_id_seq OWNED BY public.wishlist.id;


--
-- Name: allergies id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.allergies ALTER COLUMN id SET DEFAULT nextval('public.allergies_id_seq'::regclass);


--
-- Name: cart id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cart ALTER COLUMN id SET DEFAULT nextval('public.cart_id_seq'::regclass);


--
-- Name: order_items id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items ALTER COLUMN id SET DEFAULT nextval('public.order_items_id_seq'::regclass);


--
-- Name: orders id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders ALTER COLUMN id SET DEFAULT nextval('public.orders_id_seq'::regclass);


--
-- Name: products id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.products ALTER COLUMN id SET DEFAULT nextval('public.products_id_seq'::regclass);


--
-- Name: skin_assessments id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.skin_assessments ALTER COLUMN id SET DEFAULT nextval('public.skin_assessments_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: wishlist id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.wishlist ALTER COLUMN id SET DEFAULT nextval('public.wishlist_id_seq'::regclass);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.alembic_version (version_num) FROM stdin;
fdc024aa5374
\.


--
-- Data for Name: allergies; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.allergies (id, name) FROM stdin;
1	Fragrance
2	Parabens
3	Alcohol
4	Salicylic Acid
5	Niacinamide
\.


--
-- Data for Name: cart; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cart (id, product_id, quantity, created_at, user_id) FROM stdin;
2	1	3	2026-08-08 22:04:47.652438	2
14	1	1	2026-09-27 10:55:31.589362	4
\.


--
-- Data for Name: order_items; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.order_items (id, order_id, product_id, quantity, price) FROM stdin;
1	8	2	1	26.50
2	9	2	1	26.50
3	10	2	2	26.50
\.


--
-- Data for Name: orders; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.orders (id, user_id, total_amount, status, created_at) FROM stdin;
1	4	113.94	Pending	2026-08-11 12:13:58.013381
2	4	26.50	Pending	2026-08-11 12:16:27.531308
3	4	45.49	Pending	2026-08-11 12:17:46.379437
4	4	26.50	Pending	2026-08-11 12:18:44.019782
5	4	18.99	Pending	2026-08-11 12:22:32.634995
6	4	26.50	Pending	2026-08-11 12:23:14.285644
7	4	18.99	Pending	2026-08-11 12:37:20.855183
8	4	26.50	Pending	2026-08-16 16:42:15.668717
9	5	26.50	Pending	2026-09-26 10:12:04.399282
10	6	53.00	Pending	2026-09-30 09:28:19.265251
\.


--
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.products (id, name, brand, price, skin_type, description, category, ingredients, image, stock) FROM stdin;
1	Gentle Foaming Cleanser	CeraLume	18.99	Normal	A gentle foaming cleanser suitable for normal skin.	Cleanser	Glycerin, Fragrance, Niacinamide	cleanser1.jpg	25
2	Hyaluronic Acid Serum	Hydraine	26.50	Dry	Hydrating serum for dry skin.	Serum	Hyaluronic Acid, Glycerin	serum1.jpg	20
3	SPF 50 Matte Sunscreen	SunVeil	22.00	Oily	Lightweight matte sunscreen for oily skin.	Sunscreen	Zinc Oxide, Niacinamide	sunscreen1.jpg	30
4	Niacinamide Balancing Gel	Balanzé	24.75	Combination	Balancing moisturizer for combination skin.	Moisturizer	Niacinamide, Aloe Vera	gel1.jpg	15
5	Aloe Vera Gel Moisturizer	PureLeaf	16.25	Normal	Lightweight daily moisturizer for normal skin.	Moisturizer	Aloe Vera, Glycerin	moisturizer1.jpg	25
6	Ceramide Barrier Cream	Ceravive	29.99	Dry	Rich cream that supports the skin barrier.	Moisturizer	Ceramides, Hyaluronic Acid	cream1.jpg	18
7	Salicylic Acid Cleanser	ClearSkin Co.	14.50	Oily	Cleanser designed to remove excess oil.	Cleanser	Salicylic Acid, Glycerin	cleanser2.jpg	22
8	Vitamin C Brightening Serum	GlowLab	32.00	Combination	Brightening serum for combination skin.	Serum	Vitamin C, Niacinamide	serum2.jpg	12
9	Hydra Glow Serum	SkinNova	24.82	Dry Skin	a  hydrating serum for dry	Serum	hyaluronic acid,ceramides		50
\.


--
-- Data for Name: skin_assessments; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.skin_assessments (id, user_id, skin_type, dry_score, oily_score, normal_score, combination_score, created_at) FROM stdin;
1	1	Normal Skin	2	0	5	3	2026-08-08 17:46:17.081688
2	1	Oily Skin	3	5	2	0	2026-08-08 18:06:17.9902
3	2	Combination Skin	1	1	2	6	2026-08-08 22:43:27.722688
4	2	Combination Skin	1	1	2	6	2026-08-08 23:00:37.770469
\.


--
-- Data for Name: user_allergies; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_allergies (user_id, allergy_id) FROM stdin;
1	3
1	1
6	1
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, username, email, password, created_at, role) FROM stdin;
1	testuser	test@example.com	scrypt:32768:8:1$DiqzHnhz1DBTcWya$52d850573c3cf5e236ac07a9e426bd34c5882fbbb7e8ecd4373fc253a2634e5e109f17fb17d5e91f33910dcc17886713cbc19603426f8bc70a5abed7c8f6f97a	2026-08-08 13:22:56.309504	customer
2	user	skin@gmail.com	scrypt:32768:8:1$EVy4V15TZRo6mPBk$e9804a6058e5288e7ef17b596404db80254da6a1f3a60f1a76492d93f3138f093eeadfa4f85102c1a1bf205683db9d3286861b9e84894ecfaffc0a625519bffa	2026-08-08 13:23:42.051884	customer
3	Elle	elle@gmail.com	scrypt:32768:8:1$FyZJ68AVLXzEPkqi$c4bd3b96e22b9753953c22043febb53403e0a560b3c47954373a9a7888c44de33298d3e78d7e58b38cfb69b946367dc5dd0e3cbd90365bad052aaabb3f0c2605	2026-08-08 23:05:15.522149	customer
5	h	h@gmail.com	scrypt:32768:8:1$Cq27Od842v4HJsao$de129195fed6b02f44deaf819a10caab838e256549ffa72ce22d5daed61c36343ef8d97d07d444659b1e60e05681b86e7e4cda26545d6ee2149a9273b95b29a8	2026-09-26 10:10:11.201278	customer
4	palak	p@gmail.com	scrypt:32768:8:1$aZUXrlbXa1rjdVZ5$6c10a531f4499710d4bbd23d32f28f4da168746ec80de72397b4e1cca07d3889791bb3e9e8a6fc55261bda4890f3e2072480b3e3489ac8b104f2a8c706cecfe2	2026-08-10 22:52:12.77913	admin
6	nidhi	n@gmail.com	scrypt:32768:8:1$mXAVwfkvEdeR5ys0$8703c5c8d6293eab69a33dcdf4b77d6f2dd7dda7797a081bbb74d37e5ab12579b085edb37748c5238253bd1c7dde957e126b7aa94733dfd039c12d9983d75d68	2026-09-30 09:25:01.743916	admin
7	amisha	ah@gmail.com	scrypt:32768:8:1$4cyvBubRV11z85ne$4101c7ef3af11a66fed84400502e12c8cb235dde20a99ea3072ff2e8fdcb28b79d78181d91cedfc03de489262440d72d99f94da63f267be89098ffa13c3b795f	2026-09-30 11:42:37.870732	admin
\.


--
-- Data for Name: wishlist; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.wishlist (id, user_id, product_id, created_at) FROM stdin;
3	1	1	2026-08-08 19:42:40.905736
6	4	3	2026-09-27 16:28:41.301834
7	4	7	2026-09-27 16:29:24.401841
\.


--
-- Name: allergies_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.allergies_id_seq', 5, true);


--
-- Name: cart_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.cart_id_seq', 15, true);


--
-- Name: order_items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.order_items_id_seq', 3, true);


--
-- Name: orders_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.orders_id_seq', 10, true);


--
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.products_id_seq', 10, true);


--
-- Name: skin_assessments_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.skin_assessments_id_seq', 4, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 7, true);


--
-- Name: wishlist_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.wishlist_id_seq', 7, true);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: allergies allergies_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.allergies
    ADD CONSTRAINT allergies_name_key UNIQUE (name);


--
-- Name: allergies allergies_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.allergies
    ADD CONSTRAINT allergies_pkey PRIMARY KEY (id);


--
-- Name: cart cart_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cart
    ADD CONSTRAINT cart_pkey PRIMARY KEY (id);


--
-- Name: order_items order_items_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT order_items_pkey PRIMARY KEY (id);


--
-- Name: orders orders_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT orders_pkey PRIMARY KEY (id);


--
-- Name: products products_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (id);


--
-- Name: skin_assessments skin_assessments_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.skin_assessments
    ADD CONSTRAINT skin_assessments_pkey PRIMARY KEY (id);


--
-- Name: wishlist unique_user_product; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.wishlist
    ADD CONSTRAINT unique_user_product UNIQUE (user_id, product_id);


--
-- Name: user_allergies user_allergies_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_allergies
    ADD CONSTRAINT user_allergies_pkey PRIMARY KEY (user_id, allergy_id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: wishlist wishlist_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.wishlist
    ADD CONSTRAINT wishlist_pkey PRIMARY KEY (id);


--
-- Name: cart fk_cart_product; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cart
    ADD CONSTRAINT fk_cart_product FOREIGN KEY (product_id) REFERENCES public.products(id) ON DELETE CASCADE;


--
-- Name: cart fk_cart_user; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cart
    ADD CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: order_items fk_order_items_order; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES public.orders(id) ON DELETE CASCADE;


--
-- Name: order_items fk_order_items_product; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) REFERENCES public.products(id) ON DELETE CASCADE;


--
-- Name: orders fk_orders_user; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: wishlist fk_wishlist_product; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.wishlist
    ADD CONSTRAINT fk_wishlist_product FOREIGN KEY (product_id) REFERENCES public.products(id) ON DELETE CASCADE;


--
-- Name: wishlist fk_wishlist_user; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.wishlist
    ADD CONSTRAINT fk_wishlist_user FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: skin_assessments skin_assessments_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.skin_assessments
    ADD CONSTRAINT skin_assessments_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: user_allergies user_allergies_allergy_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_allergies
    ADD CONSTRAINT user_allergies_allergy_id_fkey FOREIGN KEY (allergy_id) REFERENCES public.allergies(id) ON DELETE CASCADE;


--
-- Name: user_allergies user_allergies_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_allergies
    ADD CONSTRAINT user_allergies_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict 0x67WErHO8PtMnJ7Sus3pHcvlDJiAo9erUHGJ4U5bbYj3oXlL8KhqAn4cKXoYHl

