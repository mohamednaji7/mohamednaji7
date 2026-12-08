
ALTER Table people 
    RENAME to users;

ALTER TABLE users
    RENAME COLUMN handle to username;
    
ALTER TABLE users
    ADD COLUMN password TEXT;
 
-- TEST SUITE, DON'T TOUCH BELOW THIS LINE --

pragma table_info('users');
