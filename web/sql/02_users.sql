-- Logins of the household. Accounts come from tools/create_user.php. Apply once.

CREATE TABLE users (
    name VARCHAR(32) CHARACTER SET ascii NOT NULL PRIMARY KEY,
    password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- One row per browser. Only the SHA-256 of the session id is kept.
CREATE TABLE sessions (
    id_hash CHAR(64) NOT NULL PRIMARY KEY,
    data TEXT NOT NULL,
    member BOOLEAN NOT NULL,
    last_used DATETIME NOT NULL,
    KEY (last_used)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Login attempts of the last 15 minutes that did not succeed.
CREATE TABLE login_failures (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    client VARCHAR(45) NOT NULL,
    time DATETIME NOT NULL,
    KEY (client),
    KEY (time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
