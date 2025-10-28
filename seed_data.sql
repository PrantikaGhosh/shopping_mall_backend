USE shopping_mall;

-- 1) Wipe existing data
SET FOREIGN_KEY_CHECKS=0;
TRUNCATE TABLE transactions;
TRUNCATE TABLE inventory;
SET FOREIGN_KEY_CHECKS=1;

-- 2) Seed inventory with your list (quantity, cost_price, selling_price)
INSERT INTO inventory (product_name, available_quantity, cost_price, selling_price) VALUES
  ('Basmati Rice',       626, 262, 301),
  ('Brown Rice',         122, 215, 228),
  ('Wheat Flour',        444,  88, 111),
  ('Maida',               92, 253, 297),
  ('Rava',               412, 248, 281),
  ('Poha',               390, 185, 201),
  ('Oats',               426,  51,  84),
  ('Cornflakes',         997,  65,  73),
  ('Barley',             557, 236, 249),
  ('Semolina',           886, 259, 279),
  ('Dalia',              278, 110, 131),
  ('Multigrain Atta',     77, 109, 153),
  ('Toor Dal',           889, 195, 222),
  ('Chana Dal',          437, 282, 299),
  ('Moong Dal',          409, 233, 254),
  ('Masoor Dal',         130, 244, 288),
  ('Urad Dal',           422,  89, 105),
  ('Rajma',              255, 162, 194),
  ('Kabuli Chana',       552, 250, 257),
  ('Green Gram',          49, 183, 194),
  ('Black Eyed Beans',   672, 135, 149),
  ('Horse Gram',         253, 117, 166),
  ('Lobia',              790,  77, 103),
  ('Yellow Moong Dal',    59,  56,  93),
  ('Sunflower Oil',      512, 172, 183),
  ('Mustard Oil',        290, 198, 228),
  ('Groundnut Oil',      765, 204, 250),
  ('Coconut Oil',        205,  52,  97),
  ('Soybean Oil',        283, 211, 236),
  ('Sesame Oil',         949, 256, 292),
  ('Turmeric Powder',    970,  65,  94),
  ('Red Chili Powder',   898,  60,  82),
  ('Coriander Powder',   423, 233, 246),
  ('Cumin Seeds',        571,  60,  94),
  ('Garam Masala',       106, 257, 262),
  ('Black Pepper',       935, 234, 284),
  ('Cardamom',           341, 135, 184),
  ('Cinnamon',            74, 107, 150),
  ('Cloves',             435,  67, 114),
  ('Asafoetida',         968, 127, 171),
  ('Bay Leaves',         902, 156, 206),
  ('Fenugreek Seeds',    120, 136, 166),
  ('Sugar',              680, 297, 339),
  ('Brown Sugar',        855, 279, 324),
  ('Rock Salt',           16, 293, 340),
  ('Table Salt',          18, 183, 228),
  ('Jaggery',            412, 103, 153),
  ('Black Salt',         509, 148, 196),
  ('Tea Powder',         519,  80, 114),
  ('Green Tea',           31, 241, 288),
  ('Coffee Powder',      466,  78, 121),
  ('Instant Coffee',     242, 108, 118),
  ('Lemon Tea',          920, 243, 267),
  ('Herbal Tea',         292, 127, 177),
  ('Cashews',            359, 201, 222),
  ('Almonds',            330, 261, 286),
  ('Raisins',            665,  57,  78),
  ('Walnuts',            728,  55,  89),
  ('Pistachios',         941, 268, 277),
  ('Dates',              814,  83, 108),
  ('Dried Figs',         371, 220, 254),
  ('Fox Nuts',            88,  75,  89),
  ('Besan',              449,  97, 145),
  ('Tamarind',           641, 133, 173),
  ('Pickle',             214, 204, 232),
  ('Papad',              149,  72,  90),
  ('Vermicelli',         914,  56,  83),
  ('Instant Noodles',    601,  97, 105),
  ('Honey',              840,  71, 118),
  ('Bread Crumbs',       540, 220, 236),
  ('Baking Soda',        496, 253, 282),
  ('Baking Powder',      318, 157, 175),
  ('Vinegar',            464, 188, 213),
  ('Soya Chunks',        437, 210, 251),
  ('Whole Milk',         839,  43,  53),
  ('Low-Fat Milk',       704, 119, 152),
  ('Cheddar Cheese',     211,  88, 125),
  ('Butter',             998,  30,  56),
  ('Yogurt',             247,  46,  69),
  ('Cream Cheese',       407, 124, 143),
  ('Paneer',             974, 104, 134),
  ('Mozzarella Cheese',  631, 107, 122),
  ('Ghee',                72, 107, 135),
  ('Fresh Cream',        227,  65, 102),
  ('White Bread',        801,  75, 110),
  ('Whole Wheat Bread',   79, 186, 213),
  ('Burger Buns',        903,  60,  86),
  ('Garlic Bread',       867,  81, 100),
  ('Croissants',         812,  43,  49),
  ('Muffins',            235,  41,  63),
  ('Cake Slice',         631, 117, 148),
  ('Cookies',            614,  76, 101),
  ('Brown Bread',        713, 192, 215),
  ('Pizza Base',         108,  96, 115),
  ('Orange Juice',       684,  29,  68),
  ('Apple Juice',        997, 144, 175),
  ('Cola',               796,  34,  56),
  ('Lemonade',           665,  43,  62),
  ('Energy Drink',       439, 191, 210),
  ('Sports Drink',       574, 146, 182),
  ('Coconut Water',      607,  93, 105),
  ('Mango Drink',        707,  97, 125),
  ('Iced Tea',           993,  89, 115),
  ('Sparkling Water',    786, 143, 169),
  ('Potato Chips',        41, 182, 200),
  ('Corn Puffs',          40, 166, 189),
  ('Popcorn',            936, 165, 190),
  ('Chocolate Bar',      873,  57,  93),
  ('Granola Bar',        129,  48,  67),
  ('Trail Mix',          447, 181, 212),
  ('Pretzels',           743, 174, 183),
  ('Biscuits',           816,  63,  90),
  ('Nachos',             599, 114, 144),
  ('Snack Mix',          516,  37,  55),
  ('Frozen Peas',        584,  46,  76),
  ('Frozen Corn',        155,  37,  75),
  ('Frozen Pizza',       520, 165, 186),
  ('Frozen French Fries',411,  51,  77),
  ('Frozen Chicken Nuggets',590,173,202),
  ('Frozen Paratha',      97, 149, 171),
  ('Frozen Mixed Veggies',418,183,188),
  ('Frozen Fish Fillets',674,195,227),
  ('Frozen Dumplings',    677,  56,  67),
  ('Frozen Spinach',      482, 102, 139),
  ('Toothpaste',         205,  20,  42),
  ('Toothbrush',         364,  99, 125),
  ('Shampoo',            823,  31,  52),
  ('Conditioner',        903,  68,  89),
  ('Body Wash',           76,  43,  80),
  ('Hand Wash',          722, 183, 190),
  ('Deodorant',          403,  91, 123),
  ('Face Wash',          908,  98, 109),
  ('Mouthwash',          607, 119, 138),
  ('Lotion',             277,  33,  71),
  ('Dishwashing Liquid', 702, 170, 204),
  ('Laundry Detergent',  417,  95, 133),
  ('Glass Cleaner',      512, 195, 226),
  ('Toilet Cleaner',     452, 161, 201),
  ('Surface Cleaner',    541,  38,  68),
  ('Bathroom Cleaner',   313,  71,  76),
  ('Floor Cleaner',      751, 199, 211),
  ('Disinfectant Spray', 625,  45,  76),
  ('Bleach',             971,  32,  60),
  ('Drain Cleaner',      223,  87, 101),
  ('Toilet Paper',       959,  98, 130),
  ('Paper Towels',       144, 139, 164),
  ('Napkins',             81,  45,  61),
  ('Facial Tissues',     445,  33,  71),
  ('Paper Cups',         228, 156, 178),
  ('Paper Plates',       981,  73,  82),
  ('Sticky Notes',       924,  38,  70),
  ('Notebook',           812,  49,  58),
  ('Envelopes',          393,  85,  90),
  ('Printer Paper',      569, 154, 177);

-- 3) Procedure to seed 30 days of mixed in/out transactions
DELIMITER $$
CREATE PROCEDURE seed_transactions_mixed()
BEGIN
  DECLARE cur_date       DATE;
  DECLARE end_date       DATE;
  DECLARE sale_count     INT;
  DECLARE sale_idx       INT;
  DECLARE refill_count   INT;
  DECLARE refill_idx     INT;
  DECLARE group_count    INT;
  DECLARE event_ts       DATETIME;
  DECLARE total_products INT;

  SELECT COUNT(*) INTO total_products FROM inventory;

  SET cur_date = DATE_SUB(CURDATE(), INTERVAL 29 DAY);
  SET end_date = CURDATE();

  WHILE cur_date <= end_date DO
    -- —— SALES EVENTS (5–15 baskets) ——
    SET sale_count = FLOOR(5 + RAND()*11);
    SET sale_idx = 1;
    WHILE sale_idx <= sale_count DO
      SET event_ts = CONCAT(
        cur_date, ' ',
        LPAD(FLOOR(RAND()*24),2,'0'), ':',
        LPAD(FLOOR(RAND()*60),2,'0'), ':',
        LPAD(FLOOR(RAND()*60),2,'0')
      );
      SET group_count = FLOOR(1 + RAND()*total_products);

      INSERT INTO transactions (product_id, money_status, quantity, amount, `timestamp`)
      SELECT
        sub.product_id,
        'in'                    AS money_status,
        FLOOR(1 + RAND()*3)     AS quantity,
        sub.selling_price       AS amount,
        event_ts                AS `timestamp`
      FROM (
        SELECT product_id, selling_price
        FROM inventory
        ORDER BY RAND()
        LIMIT group_count
      ) AS sub;

      SET sale_idx = sale_idx + 1;
    END WHILE;

    -- —— RESTOCK EVENTS (0–3 times) ——
    SET refill_count = FLOOR(RAND()*4);
    SET refill_idx = 1;
    WHILE refill_idx <= refill_count DO
      SET event_ts = CONCAT(
        cur_date, ' ',
        LPAD(FLOOR(RAND()*24),2,'0'), ':',
        LPAD(FLOOR(RAND()*60),2,'0'), ':',
        LPAD(FLOOR(RAND()*60),2,'0')
      );
      SET group_count = FLOOR(1 + RAND()*total_products);

      INSERT INTO transactions (product_id, money_status, quantity, amount, `timestamp`)
      SELECT
        sub.product_id,
        'out'                   AS money_status,
        FLOOR(5 + RAND()*16)    AS quantity,
        sub.cost_price          AS amount,
        event_ts                AS `timestamp`
      FROM (
        SELECT product_id, cost_price
        FROM inventory
        ORDER BY RAND()
        LIMIT group_count
      ) AS sub;

      SET refill_idx = refill_idx + 1;
    END WHILE;

    SET cur_date = DATE_ADD(cur_date, INTERVAL 1 DAY);
  END WHILE;
END$$
DELIMITER ;

-- 4) Execute and drop
CALL seed_transactions_mixed();
DROP PROCEDURE seed_transactions_mixed;

