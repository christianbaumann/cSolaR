-- Choices of each account. No row means the defaults. Apply once.

-- The flow layout by screen: ids are file names of web/src/View/flow/.
CREATE TABLE preferences (
    user VARCHAR(32) CHARACTER SET ascii NOT NULL PRIMARY KEY,
    flow_phone VARCHAR(32) CHARACTER SET ascii NOT NULL,
    flow_desktop VARCHAR(32) CHARACTER SET ascii NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
