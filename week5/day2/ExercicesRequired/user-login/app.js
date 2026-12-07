const bcrypt = require("bcrypt");
const express = require("express");
const jwt = require("jsonwebtoken");

const app = express();
const PORT = process.env.PORT || 5000;
const JWT_SECRET = process.env.JWT_SECRET || "dev-only-secret-change-me";
const SALT_ROUNDS = 10;
const MAX_FAILED_ATTEMPTS = 5;
const LOCK_TIME_MS = 15 * 60 * 1000;

const users = [];

if (!process.env.JWT_SECRET) {
  console.warn("JWT_SECRET is not set; using a development-only secret.");
}

app.use(express.json());

function isStrongPassword(password) {
  return (
    typeof password === "string" &&
    password.length >= 8 &&
    /[a-z]/.test(password) &&
    /[A-Z]/.test(password) &&
    /\d/.test(password) &&
    /[^A-Za-z0-9]/.test(password)
  );
}

function publicUser(user) {
  return {
    id: user.id,
    username: user.username,
    email: user.email,
    role: user.role,
  };
}

function findUser(username) {
  const normalized = String(username || "").trim().toLowerCase();
  return users.find((user) => user.username.toLowerCase() === normalized);
}

function authenticate(req, res, next) {
  const header = req.headers.authorization || "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;

  if (!token) {
    return res.status(401).json({ error: "Bearer token required." });
  }

  try {
    const payload = jwt.verify(token, JWT_SECRET);
    const user = users.find((item) => item.id === payload.sub);

    if (!user) {
      return res.status(401).json({ error: "Invalid token." });
    }

    req.user = user;
    next();
  } catch (error) {
    return res.status(401).json({ error: "Invalid or expired token." });
  }
}

function requireRole(role) {
  return (req, res, next) => {
    if (req.user.role !== role) {
      return res.status(403).json({ error: "Insufficient permissions." });
    }

    next();
  };
}

app.post("/api/register", async (req, res) => {
  const { username, email, password, role, adminKey } = req.body || {};

  if (
    typeof username !== "string" ||
    !/^[a-zA-Z0-9_]{3,20}$/.test(username.trim())
  ) {
    return res.status(400).json({
      error: "username must be 3-20 characters and use letters, numbers or underscores.",
    });
  }

  if (
    typeof email !== "string" ||
    !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())
  ) {
    return res.status(400).json({ error: "A valid email is required." });
  }

  if (!isStrongPassword(password)) {
    return res.status(400).json({
      error:
        "password must be at least 8 characters and include lowercase, uppercase, a number and a special character.",
    });
  }

  if (findUser(username)) {
    return res.status(409).json({ error: "Username is already taken." });
  }

  const canBeAdmin =
    process.env.ADMIN_REGISTRATION_KEY &&
    adminKey === process.env.ADMIN_REGISTRATION_KEY;
  const passwordHash = await bcrypt.hash(password, SALT_ROUNDS);
  const user = {
    id: users.length + 1,
    username: username.trim(),
    email: email.trim().toLowerCase(),
    passwordHash,
    role: canBeAdmin ? "admin" : "user",
    failedAttempts: 0,
    lockedUntil: 0,
  };

  users.push(user);

  res.status(201).json({
    message: "User registered.",
    user: publicUser(user),
  });
});

app.post("/api/login", async (req, res) => {
  const { username, password } = req.body || {};

  if (typeof username !== "string" || typeof password !== "string") {
    return res.status(400).json({ error: "username and password are required." });
  }

  const user = findUser(username);

  if (!user) {
    return res.status(401).json({ error: "Invalid credentials." });
  }

  if (user.lockedUntil > Date.now()) {
    return res.status(423).json({
      error: "Account is locked after too many failed attempts.",
      retryAfterSeconds: Math.ceil((user.lockedUntil - Date.now()) / 1000),
    });
  }

  if (user.lockedUntil) {
    user.failedAttempts = 0;
    user.lockedUntil = 0;
  }

  const passwordMatches = await bcrypt.compare(password, user.passwordHash);

  if (!passwordMatches) {
    user.failedAttempts += 1;

    if (user.failedAttempts >= MAX_FAILED_ATTEMPTS) {
      user.lockedUntil = Date.now() + LOCK_TIME_MS;

      return res.status(423).json({
        error: "Account locked after 5 failed login attempts.",
        retryAfterSeconds: Math.ceil(LOCK_TIME_MS / 1000),
      });
    }

    return res.status(401).json({
      error: "Invalid credentials.",
      attemptsRemaining: MAX_FAILED_ATTEMPTS - user.failedAttempts,
    });
  }

  user.failedAttempts = 0;
  user.lockedUntil = 0;

  const token = jwt.sign(
    { sub: user.id, username: user.username, role: user.role },
    JWT_SECRET,
    { expiresIn: "1h" }
  );

  res.json({
    message: "Login successful.",
    token,
    tokenType: "Bearer",
    expiresIn: "1h",
    user: publicUser(user),
  });
});

app.get("/api/profile", authenticate, (req, res) => {
  res.json({ user: publicUser(req.user) });
});

app.get("/api/admin", authenticate, requireRole("admin"), (req, res) => {
  res.json({
    message: "Admin area.",
    users: users.map(publicUser),
  });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`User login API running at http://localhost:${PORT}`);
});

module.exports = app;
