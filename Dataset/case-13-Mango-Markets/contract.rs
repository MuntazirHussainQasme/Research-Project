use mango::state::{MangoAccount, MangoCache, MangoGroup};
use solana_program::program_error::ProgramError;

pub fn compute_health(
    mango_group: &MangoGroup,
    mango_account: &MangoAccount,
    mango_cache: &MangoCache,
) -> Result<I80F48, ProgramError> {
    let mut health = I80F48::ZERO;

    for i in 0..mango_group.num_oracles {
        let token_deposits = mango_account.deposits[i];
        let token_borrows = mango_account.borrows[i];

        let oracle_price = mango_cache.price_cache[i].price;

        let deposit_value = token_deposits.checked_mul(oracle_price).unwrap();
        let borrow_value = token_borrows.checked_mul(oracle_price).unwrap();

        health = health.checked_add(deposit_value).unwrap();
        health = health.checked_sub(borrow_value).unwrap();
    }

    Ok(health)
}