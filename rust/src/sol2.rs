use std::collections::HashMap;

const ORDER: [char; 6] = ['r', 'o', 'y', 'g', 'b', 'v'];

fn jump_length(current: char, new: char) -> usize {
    let current_idx = ORDER.iter().position(|&ch| ch == current).unwrap();
    let new_idx = ORDER.iter().position(|&ch| ch == new).unwrap();
    if current == new {
        return ORDER.len();
    };
    if ORDER[current_idx + 1..].contains(&new) {
        return new_idx - current_idx;
    };
    return ORDER.len() - current_idx + new_idx
}

// Rearrange in place the program
fn rearrange_program(program: &mut [char]) {
    let mut counts: HashMap<char, usize> = HashMap::new();
    for &ch in program.iter() {
        let c = counts.entry(ch).or_insert(0);
        *c += 1;
    }
    
    // Put reds in front (if any)
    let mut offset = 0;
    if counts.contains_key(&'r') {
        let count = counts.get(&'r').copied().unwrap();
        program[offset..offset + count].fill('r');
        offset += count;
    }

    for &ch in ORDER[1..].iter().rev() {
        if counts.contains_key(&ch){
            let count = counts.get(&ch).copied().unwrap();
            program[offset..offset + count].fill(ch);
            offset += count;
        }
    }
}

fn algorithm(rearrange: bool) -> usize {
    let input = include_str!("../../inputs/p2.txt");
    let mut program: Vec<char> = input.chars().collect();

    if rearrange {
        rearrange_program(&mut program);
    };

    let mut result = 0;
    let mut current = 'r';
    for &p in &program {
        result += jump_length(current, p);
        current = p;
    }

    return result;
}

fn main() {
    println!("{}", algorithm(true));
}