use std::collections::HashMap;

/// Prints the product of up to `n` distinct IDs, ranked by frequency.
///
/// If `most_common` is `true`, ranks the most frequent IDs first; otherwise,
/// ranks the least frequent IDs first.
fn algorithm(most_common: bool, n: usize) {
    let input = include_str!("../../../inputs/p1.txt");
    let mut counts: HashMap<&str, usize> = HashMap::new();

    for id in input.lines() {
        let count = counts.entry(id).or_insert(0);
        *count += 1;
    }

    let mut ranked: Vec<_> = counts.into_iter().collect();
    if most_common {
        ranked.sort_by_key(|pair| std::cmp::Reverse(pair.1));
    } else {
        ranked.sort_by_key(|pair| pair.1);
    }


    let mut product = 1;
    for (id, _) in ranked.into_iter().take(n) {
        let number = id.trim().parse::<i32>().unwrap();
        product *= number;
    }
    println!("{product}");
}

/// Prints the product of the three least frequent IDs.
fn main() {
    algorithm(false, 3);
}
