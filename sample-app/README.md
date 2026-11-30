# TechMart Demo Store

A simple e-commerce application built for demonstrating software testing concepts.

## Features

- Product listing with filtering and sorting
- Shopping cart functionality
- User registration and login
- Checkout process
- RESTful API

## Setup

```bash
cd sample-app
npm install
npm start
```

The app will run on http://localhost:3000

For automated tests, start it with `npm run start:test` instead. That also enables a test-only
endpoint, `POST /api/test/reset`, which restores the seed stock and user list (sessions and carts
are left alone). It is off with plain `npm start`.

## Docker

From the repo root, `docker compose up app` builds `sample-app/Dockerfile` and serves the store
on http://localhost:3000 with `TECHMART_TEST_API=1`, so pytest can reset seed data. Stop it with
`docker compose down`.

## Demo Credentials

- Email: demo@techmart.com
- Password: demo123

## API Endpoints

### Products
- `GET /api/products` - Get all products (supports query params: category, search, minPrice, maxPrice)
- `GET /api/products/:id` - Get single product

### Cart
- `GET /api/cart` - Get cart contents
- `POST /api/cart` - Add item to cart (body: { productId, quantity })
- `PUT /api/cart/:productId` - Update cart item quantity
- `DELETE /api/cart/:productId` - Remove item from cart
- `DELETE /api/cart` - Clear cart

### Auth
- `POST /api/login` - Login (body: { email, password })
- `POST /api/register` - Register (body: { name, email, password })
- `POST /api/logout` - Logout
- `GET /api/user` - Get current user

### Checkout
- `POST /api/checkout` - Place order (body: { shipping: { address, city, zip, ... } })

### Health
- `GET /api/health` - Health check endpoint
