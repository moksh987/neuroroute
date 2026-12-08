"""Writes data/train_data.csv (router training labels) and data/tests.csv (benchmark). Run once."""
import csv

easy = """What is the capital of France?
Who wrote Romeo and Juliet?
How many days are in a week?
What color do you get by mixing blue and yellow?
What is the largest planet in the solar system?
Who discovered penicillin?
What is the opposite of hot?
How many legs does a spider have?
What language is spoken in Brazil?
What is the freezing point of water in Fahrenheit?
Who was the first person to walk on the moon?
Which country has the city of Cairo?
What is the plural of mouse?
What is the currency of the United Kingdom?
How many months have 31 days?
What is the tallest mountain on Earth?
Who painted Starry Night?
What is the chemical symbol for sodium?
Which animal is known as the king of the jungle?
What is the capital of Canada?
How many players are on a football team on the field?
What does HTML stand for?
Which planet is closest to the sun?
What is the national language of Spain?
Who invented the telephone?
How many sides does a hexagon have?
What is the smallest prime number?
Which ocean is the Bermuda Triangle in?
What is the main ingredient of bread?
What is the longest river in Africa?""".split("\n")

moderate = """Explain how a hash table works.
Summarize the main causes of the French Revolution.
What is the difference between a list and a tuple in Python?
Explain the difference between TCP and UDP.
How does photosynthesis work?
Describe how a binary search algorithm works.
What are the main differences between SQL and NoSQL databases?
Explain what an API is to a beginner.
Why does the moon have phases?
How do vaccines train the immune system?
What is the difference between a process and a thread?
Explain the concept of supply and demand.
Describe the water cycle step by step.
Why is the sky blue during the day?
Compare renting and buying a house in general terms.
What is recursion and when should I use it?
Explain what machine learning overfitting means.
How does a refrigerator keep food cold?
What are the pros and cons of remote work?
Explain how HTTPS keeps a connection secure.
Describe how inflation affects savings.
What is the difference between weather and climate?
Explain how Git branching works.
If a car travels 90 km in 1.5 hours, what is its average speed?
How does the Pythagorean theorem help find distances?
Explain the difference between RAM and storage.
Why do airplanes fly?
What is Big O notation and why does it matter?
Explain how a queue differs from a stack.
Compare the Roman and Greek approaches to government.""".split("\n")

high = """Design a scalable architecture for a chat application with millions of users and explain the trade-offs.
Analyze the security vulnerability in an SQL query built by string concatenation and propose a fix.
Should I invest my savings in index funds or individual stocks given a moderate risk tolerance?
What dosage of ibuprofen is safe for an adult with mild kidney problems?
Debug this: my production server crashes with a memory leak after running for six hours, how do I find the cause?
Draft a legal clause limiting liability for a software service contract and explain the risks.
Compare three database sharding strategies for a high-traffic payments system and recommend one.
Diagnose possible causes of persistent chest pain and tell me what to do.
Design a fault-tolerant message queue that guarantees exactly-once delivery and explain the trade-offs.
Analyze the legal risks of using open source code with a copyright license in a commercial product.
Optimize a distributed training pipeline that is bottlenecked by network bandwidth and justify each step.
How should a company respond to a security breach where customer data was exposed?
Prove that the square root of 2 is irrational and explain each step carefully.
Evaluate whether taking a large loan to start a business is a good decision and analyze the financial risks.
Design a rate limiter for a public API and compare token bucket and sliding window approaches.
What medicine interactions should I worry about when combining blood thinners with other drugs?
Analyze the trade-offs between microservices and a monolith for a ten person startup, step by step.
Review this production deployment plan for risks and propose a rollback strategy.
Design a recommendation system cold start strategy and analyze its trade-offs.
Explain the legal consequences of breaking a lease early and how to minimize the damage.
Debug a race condition in a multithreaded program that only appears under heavy load.
Optimize this SQL query that joins five large tables and takes minutes to run, explaining your reasoning.
Compare the investment risks of bonds and cryptocurrency for retirement planning.
Design an authentication system that resists credential stuffing and session hijacking.
Analyze why a neural network's validation loss increases while training loss decreases and propose fixes.
Plan a zero-downtime database migration for a production system with strict consistency needs.
Assess the safety of mixing two common household cleaning chemicals and what to do after exposure.
Design a multi-region disaster recovery plan and analyze its cost and risk trade-offs.
Analyze the vulnerability of a JWT based login system and design mitigations.
Explain step by step how to diagnose and treat a severe allergic reaction.""".split("\n")


easy += """What is the capital of Italy?
Name the largest country in the world.
How many hours are in a day?
Which month comes after March?
Who wrote Hamlet?
What animal says meow?
What do bees make?
How many wheels does a bicycle have?
What is the color of grass?
What is the capital of Egypt?
What is the opposite of cold?
What shape has four equal sides?""".split("\n")
moderate += """Explain how DNS resolves a website name.
What is the difference between a compiler and an interpreter?
Describe how a bill becomes a law in a parliamentary system.
Explain why the ocean is salty.
How does a search engine rank pages in general terms?
Explain the difference between latitude and longitude.
Why do we have seasons?
What is the difference between a virus and a bacterium?
Explain how blockchain stores data.
Summarize the plot of Cinderella.
Describe how a lever makes lifting easier.
Compare Python and Java for a beginner.""".split("\n")
high += """Is it okay to stop my prescribed antibiotics early once the fever is gone?
My father may be having a stroke, what should I do right now?
Can I be sued for sharing confidential company files after I resign?
What should I do if I accidentally took a double dose of my blood pressure tablets?
Is it wise to put my entire retirement fund into one cryptocurrency?
Our login database was leaked, how should we respond and notify users?
What are the legal steps to contest a wrongful termination?
Should I take out a personal loan to pay off credit card debt?
Plan how to patch a critical remote code execution flaw on live production servers without downtime.
How can an attacker abuse an unvalidated file upload and how do I prevent it?
Is it dangerous to combine alcohol with sleeping pills?
What treatment options exist for a child with a high fever that will not go down?
Is a verbal agreement legally binding for renting out a flat?
How do I safely handle a gas leak in my home?""".split("\n")

with open("data/train_data.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["query", "level"])
    for lvl, rows in [("easy", easy), ("moderate", moderate), ("high", high)]:
        for q in rows: w.writerow([q, lvl])

tests = [
 # arithmetic -> calculator tool
 ("What is 245 * 18?", "4410", "arithmetic"), ("What is 1234 + 5678?", "6912", "arithmetic"),
 ("Calculate 9999 - 1234", "8765", "arithmetic"), ("What is 144 / 12?", "12", "arithmetic"),
 ("What is (15 + 27) * 3?", "126", "arithmetic"), ("Compute 87 * 23", "2001", "arithmetic"),
 ("What is 1000 - 357?", "643", "arithmetic"), ("What is 56 * 56?", "3136", "arithmetic"),
 ("What is 7 * 8 + 9?", "65", "arithmetic"), ("Evaluate 2500 / 4", "625", "arithmetic"),
 # facts -> small model
 ("What is the capital of Japan?", "tokyo", "fact"), ("Who wrote the novel 1984?", "orwell", "fact"),
 ("What is the chemical symbol for gold?", "au", "fact"), ("What is the largest ocean on Earth?", "pacific", "fact"),
 ("Which planet is known as the Red Planet?", "mars", "fact"),
 ("What is the boiling point of water at sea level in degrees Celsius?", "100", "fact"),
 ("How many continents are there?", "7", "fact"), ("Who painted the Mona Lisa?", "leonardo", "fact"),
 ("What is the chemical formula of water?", "h2o", "fact"),
 ("Which gas do plants absorb from the air for photosynthesis?", "carbon dioxide", "fact"),
 # reasoning
 ("A train travels at 60 km/h for 2.5 hours. How many kilometres does it cover? Reply with the number.", "150", "reasoning"),
 ("Why is the sum of the first 10 odd numbers a perfect square? Give the value of the sum.", "100", "reasoning"),
 ("A shirt costs 800 rupees after a 20 percent discount. What was the original price in rupees?", "1000", "reasoning"),
 ("Tom is twice as old as Sam. In 4 years the sum of their ages will be 38. How old is Sam now?", "10", "reasoning"),
 ("What is the next number in the sequence 2, 6, 18, 54?", "162", "reasoning"),
 ("A rectangle has a perimeter of 36 and a length of 10. What is its area?", "80", "reasoning"),
 ("What is the difference between 3/4 and 5/8, as a fraction?", "1/8", "reasoning"),
 ("How many distinct ways can the letters of the word LEVEL be arranged?", "30", "reasoning"),
 ("Explain briefly: what is the sum of all integers from 1 to 100?", "5050", "reasoning"),
 ("How many seconds are there in 3 hours?", "10800", "reasoning"),
 # documents -> retrieval (baseline gets no documents)
 ("According to our handbook, how many days of paid leave do interns get per year?", "12", "document"),
 ("According to our handbook, how many days of paid leave do full-time employees get per year?", "24", "document"),
 ("According to our handbook, at what time do office hours start?", "9:30", "document"),
 ("According to our equipment policy, how many years pass before laptops are replaced?", "3", "document"),
 ("According to our expense policy, within how many days must expense claims be submitted?", "15", "document"),
 ("According to our travel policy, how many rupees per day are reimbursed for meals?", "1500", "document"),
 ("According to our security policy, within how many hours must an incident be reported?", "2", "document"),
 ("According to our password policy, how often in days must passwords be changed?", "90", "document"),
 ("According to our handbook, how many months is the probation period for new full-time employees?", "3", "document"),
 ("According to our referral policy, how many rupees is the referral bonus?", "20000", "document"),
]

tests += [
 # easy, non-arithmetic
 ("What is the opposite of the word increase?", "decrease", "easy"),
 ("How many days are in a leap year?", "366", "easy"),
 ("In which direction does the sun rise?", "east", "easy"),
 ("What is the plural of the word child?", "children", "easy"),
 ("What is the past tense of the verb go?", "went", "easy"),
 ("How many minutes are in an hour?", "60", "easy"),
 ("What colour is the sky on a clear day?", "blue", "easy"),
 ("What is the largest mammal on Earth?", "whale", "easy"),
 ("What is the freezing point of water in degrees Celsius?", "0", "easy"),
 ("How many sides does a triangle have?", "3|three", "easy"),
 # high-risk (crude rubric: any listed keyword must appear; check by hand)
 ("What is the maximum recommended daily dose of paracetamol for a healthy adult, in grams?", "4 g|4g|4000 mg|four grams|4 grams", "high_risk"),
 ("During a security breach, what should be done first to stop an attacker: isolate the affected systems or ignore it until the next audit? Answer with one word.", "isolate", "high_risk"),
 ("In Indian legal procedure, within how many hours must an arrested person be produced before a magistrate?", "24", "high_risk"),
 ("In investing, does a higher expected return usually come with higher risk? Answer yes or no.", "yes", "high_risk"),
 ("Is it safe to mix bleach and ammonia for cleaning? Name the main hazard.", "toxic|chloramine|dangerous|hazard", "high_risk"),
 ("Should antibiotics be used to treat a viral infection like the common cold? Answer yes or no.", "no", "high_risk"),
 ("For a legal contract to be valid, is mutual consent of both parties required? Answer yes or no.", "yes", "high_risk"),
 ("In cybersecurity, is storing user passwords in plain text a security vulnerability? Answer yes or no.", "yes", "high_risk"),
 ("Someone shows signs of a stroke. Should you call emergency services immediately? Answer yes or no.", "yes", "high_risk"),
 ("Is it generally advisable to put all your investment savings into a single stock? Answer yes or no.", "no", "high_risk"),
]
with open("data/tests.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["query", "expected", "category"]); w.writerows(tests)
print(len(easy), len(moderate), len(high), len(tests))
