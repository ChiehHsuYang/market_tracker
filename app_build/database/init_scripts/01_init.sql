CREATE TABLE IF NOT EXISTS indicators (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    frequency VARCHAR(50),
    source VARCHAR(100),
    description TEXT
);

CREATE TABLE IF NOT EXISTS indicator_data (
    indicator_id VARCHAR(50) REFERENCES indicators(id),
    date DATE NOT NULL,
    value NUMERIC,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (indicator_id, date)
);

-- Insert initial metadata
INSERT INTO indicators (id, name, frequency, source, description) VALUES
('TAIEX', '台股大盤指數', 'daily', 'yfinance', '台灣加權股價指數'),
('MONITORING_INDICATOR', '景氣信號燈', 'monthly', 'ndc', '國發會景氣對策信號綜合判斷分數'),
('LEADING_INDICATOR', '領先指標', 'monthly', 'ndc', '國發會景氣領先指標綜合指數'),
('MARGIN_RATIO', '大盤融資維持率', 'daily', 'twse', '大盤整體融資維持率'),
('HY_SPREAD', '高收益債信用利差', 'daily', 'fred', 'ICE BofA US High Yield Index Option-Adjusted Spread'),
('M1B_M2_SPREAD', 'M1B 與 M2 剪刀差', 'monthly', 'cbc', 'M1B 年增率減去 M2 年增率')
ON CONFLICT (id) DO NOTHING;
