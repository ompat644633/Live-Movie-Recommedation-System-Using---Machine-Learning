import sqlite3

conn = sqlite3.connect(r"D:\OM\Movie Recommendation\Anti gravity movie recommendation 28-07-2026\movie_recommendation.db")
cur = conn.cursor()

existing = {row[0] for row in cur.execute("SELECT title FROM movies").fetchall()}

movies = [
    {
        "title": "Million Dollar Baby",
        "release_year": 2004, "release_date": "2004-12-15",
        "runtime": 132, "director": "Clint Eastwood",
        "plot_summary": "A determined female boxer, with the help of a grizzled trainer, works toward achieving her dream of becoming a professional fighter.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 90, "popularity_score": 82,
        "keywords": "boxing, determination, tragedy, sports drama"
    },
    {
        "title": "Chicago",
        "release_year": 2002, "release_date": "2002-12-27",
        "runtime": 113, "director": "Rob Marshall",
        "plot_summary": "Two murderous women in 1920s Chicago vie for the spotlight and fight to avoid execution with the help of a slick lawyer.",
        "country": "United States", "production_company": "Miramax",
        "imdb_rating": 7.2, "rt_tomatometer": 87, "popularity_score": 78,
        "keywords": "musical, murder, trial, celebrity, jazz age"
    },
    {
        "title": "Dances with Wolves",
        "release_year": 1990, "release_date": "1990-11-21",
        "runtime": 181, "director": "Kevin Costner",
        "plot_summary": "A Civil War soldier stationed at an isolated frontier outpost befriends a Sioux tribe and undergoes a profound transformation.",
        "country": "United States", "production_company": "Tig Productions",
        "imdb_rating": 8.0, "rt_tomatometer": 87, "popularity_score": 80,
        "keywords": "native americans, civil war, frontier, friendship, transformation"
    },
    {
        "title": "Unforgiven",
        "release_year": 1992, "release_date": "1992-08-07",
        "runtime": 131, "director": "Clint Eastwood",
        "plot_summary": "A retired gunslinger reluctantly takes on one last job to collect a bounty, confronting the violence of his past.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 8.2, "rt_tomatometer": 96, "popularity_score": 84,
        "keywords": "western, revenge, redemption, violence, morality"
    },
    {
        "title": "The Deer Hunter",
        "release_year": 1978, "release_date": "1978-12-08",
        "runtime": 183, "director": "Michael Cimino",
        "plot_summary": "A group of Pennsylvania steelworkers is forever changed by their harrowing experiences during the Vietnam War.",
        "country": "United States", "production_company": "Universal Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 93, "popularity_score": 79,
        "keywords": "vietnam war, russian roulette, friendship, trauma, ptsd"
    },
    {
        "title": "Driving Miss Daisy",
        "release_year": 1989, "release_date": "1989-12-13",
        "runtime": 99, "director": "Bruce Beresford",
        "plot_summary": "An elderly Jewish widow in Atlanta forms an unlikely friendship with her African American chauffeur over the course of 25 years.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 7.3, "rt_tomatometer": 83, "popularity_score": 72,
        "keywords": "friendship, aging, racism, southern, intergenerational"
    },
    {
        "title": "Terms of Endearment",
        "release_year": 1983, "release_date": "1983-11-23",
        "runtime": 132, "director": "James L. Brooks",
        "plot_summary": "The complex relationship between a free-spirited mother and her conventional daughter spans decades of love, laughter, and loss.",
        "country": "United States", "production_company": "Paramount Pictures",
        "imdb_rating": 7.4, "rt_tomatometer": 88, "popularity_score": 74,
        "keywords": "mother-daughter, family, romance, illness, drama"
    },
    {
        "title": "Kramer vs. Kramer",
        "release_year": 1979, "release_date": "1979-12-19",
        "runtime": 105, "director": "Robert Benton",
        "plot_summary": "After his wife leaves him, a workaholic advertising executive must learn to care for his young son and confront her in a custody battle.",
        "country": "United States", "production_company": "Columbia Pictures",
        "imdb_rating": 7.8, "rt_tomatometer": 90, "popularity_score": 76,
        "keywords": "divorce, custody, father-son, parenting, family drama"
    },
    {
        "title": "The Sting",
        "release_year": 1973, "release_date": "1973-12-25",
        "runtime": 129, "director": "George Roy Hill",
        "plot_summary": "Two con artists in 1930s Chicago devise an elaborate scheme to take down a ruthless crime boss.",
        "country": "United States", "production_company": "Universal Pictures",
        "imdb_rating": 8.3, "rt_tomatometer": 93, "popularity_score": 81,
        "keywords": "con artists, caper, 1930s, revenge, jazz score"
    },
    {
        "title": "The French Connection",
        "release_year": 1971, "release_date": "1971-10-09",
        "runtime": 104, "director": "William Friedkin",
        "plot_summary": "Two NYPD detectives race to intercept a massive heroin shipment smuggled from France into New York City.",
        "country": "United States", "production_company": "Twentieth Century Fox",
        "imdb_rating": 7.7, "rt_tomatometer": 97, "popularity_score": 75,
        "keywords": "drug trafficking, detective, car chase, new york, crime thriller"
    },
    {
        "title": "Midnight Cowboy",
        "release_year": 1969, "release_date": "1969-05-25",
        "runtime": 113, "director": "John Schlesinger",
        "plot_summary": "A naive young Texan moves to New York City hoping to make it as a male prostitute but instead forms a deep bond with a sickly con man.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 7.8, "rt_tomatometer": 90, "popularity_score": 73,
        "keywords": "new york, friendship, hustler, loneliness, survival"
    },
    {
        "title": "Bonnie and Clyde",
        "release_year": 1967, "release_date": "1967-08-13",
        "runtime": 111, "director": "Arthur Penn",
        "plot_summary": "A bored housewife joins a charismatic outlaw, and the couple becomes notorious bank robbers during the Great Depression.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 7.7, "rt_tomatometer": 88, "popularity_score": 74,
        "keywords": "bank robbers, great depression, crime spree, lovers on the run, gangster"
    },
    {
        "title": "Ben-Hur",
        "release_year": 1959, "release_date": "1959-11-18",
        "runtime": 212, "director": "William Wyler",
        "plot_summary": "A Jewish prince falsely accused of treason by his adopted Roman brother endures slavery and seeks revenge through a thrilling chariot race.",
        "country": "United States", "production_company": "Metro-Goldwyn-Mayer",
        "imdb_rating": 8.1, "rt_tomatometer": 86, "popularity_score": 78,
        "keywords": "roman empire, revenge, chariot race, epic, biblical"
    },
    {
        "title": "The Bridge on the River Kwai",
        "release_year": 1957, "release_date": "1957-10-02",
        "runtime": 161, "director": "David Lean",
        "plot_summary": "British prisoners of war in a Japanese camp are forced to build a railway bridge, leading to a clash of wills and a daring sabotage mission.",
        "country": "United Kingdom", "production_company": "Columbia Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 95, "popularity_score": 80,
        "keywords": "world war ii, prisoners of war, survival, honor, sabotage"
    },
    {
        "title": "From Here to Eternity",
        "release_year": 1953, "release_date": "1953-08-05",
        "runtime": 118, "director": "Fred Zinnemann",
        "plot_summary": "The lives of several soldiers and their lovers in Hawaii intertwine in the months leading up to the attack on Pearl Harbor.",
        "country": "United States", "production_company": "Columbia Pictures",
        "imdb_rating": 7.6, "rt_tomatometer": 88, "popularity_score": 70,
        "keywords": "pearl harbor, military, romance, adultery, boxing"
    },
    {
        "title": "All About Eve",
        "release_year": 1950, "release_date": "1950-10-13",
        "runtime": 138, "director": "Joseph L. Mankiewicz",
        "plot_summary": "A seemingly naive young actress insinuates herself into the life of an aging Broadway star, hiding her ruthless ambition.",
        "country": "United States", "production_company": "Twentieth Century Fox",
        "imdb_rating": 8.2, "rt_tomatometer": 99, "popularity_score": 82,
        "keywords": "broadway, ambition, betrayal, theatre, rivalry"
    },
    {
        "title": "Sunset Boulevard",
        "release_year": 1950, "release_date": "1950-08-10",
        "runtime": 110, "director": "Billy Wilder",
        "plot_summary": "A struggling screenwriter becomes entangled with a faded silent film star who lives in a delusional fantasy of her former glory.",
        "country": "United States", "production_company": "Paramount Pictures",
        "imdb_rating": 8.4, "rt_tomatometer": 98, "popularity_score": 83,
        "keywords": "hollywood, delusion, fame, aging, film noir"
    },
    {
        "title": "The Third Man",
        "release_year": 1949, "release_date": "1949-09-03",
        "runtime": 104, "director": "Carol Reed",
        "plot_summary": "An American writer in postwar Vienna investigates the suspicious death of his friend, uncovering a web of conspiracy and black market intrigue.",
        "country": "United Kingdom", "production_company": "London Films",
        "imdb_rating": 8.1, "rt_tomatometer": 99, "popularity_score": 77,
        "keywords": "postwar vienna, mystery, noir, black market, betrayal"
    },
    {
        "title": "The Treasure of the Sierra Madre",
        "release_year": 1948, "release_date": "1948-01-24",
        "runtime": 126, "director": "John Huston",
        "plot_summary": "Two down-on-their-luck Americans in Mexico join an old prospector to hunt for gold, but greed and paranoia tear them apart.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 8.2, "rt_tomatometer": 100, "popularity_score": 79,
        "keywords": "gold rush, greed, paranoia, adventure, mexico"
    },
    {
        "title": "Double Indemnity",
        "release_year": 1944, "release_date": "1944-09-06",
        "runtime": 107, "director": "Billy Wilder",
        "plot_summary": "An insurance salesman and a femme fatale plot the murder of her husband to collect a double indemnity policy.",
        "country": "United States", "production_company": "Paramount Pictures",
        "imdb_rating": 8.3, "rt_tomatometer": 98, "popularity_score": 81,
        "keywords": "film noir, murder, insurance fraud, femme fatale, betrayal"
    },
    {
        "title": "The Grapes of Wrath",
        "release_year": 1940, "release_date": "1940-03-15",
        "runtime": 129, "director": "John Ford",
        "plot_summary": "A poor Oklahoma family displaced by the Dust Bowl journeys to California in search of a better life during the Great Depression.",
        "country": "United States", "production_company": "Twentieth Century Fox",
        "imdb_rating": 8.1, "rt_tomatometer": 91, "popularity_score": 76,
        "keywords": "great depression, dust bowl, family, migration, resilience"
    },
    {
        "title": "Mr. Smith Goes to Washington",
        "release_year": 1939, "release_date": "1939-10-19",
        "runtime": 129, "director": "Frank Capra",
        "plot_summary": "An idealistic young senator takes on a corrupt political machine in Washington D.C. with a legendary filibuster.",
        "country": "United States", "production_company": "Columbia Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 85, "popularity_score": 77,
        "keywords": "politics, corruption, idealism, filibuster, washington"
    },
    {
        "title": "It Happened One Night",
        "release_year": 1934, "release_date": "1934-02-23",
        "runtime": 105, "director": "Frank Capra",
        "plot_summary": "A spoiled heiress running away from her family falls for a roguish newspaper reporter on a cross-country bus journey.",
        "country": "United States", "production_company": "Columbia Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 98, "popularity_score": 75,
        "keywords": "screwball comedy, romance, road trip, heiress, reporter"
    },
    {
        "title": "Mutiny on the Bounty",
        "release_year": 1935, "release_date": "1935-11-22",
        "runtime": 132, "director": "Frank Lloyd",
        "plot_summary": "The tyrannical Captain Bligh pushes his crew to the breaking point, leading to a famous mutiny aboard the HMS Bounty.",
        "country": "United States", "production_company": "Metro-Goldwyn-Mayer",
        "imdb_rating": 7.7, "rt_tomatometer": 90, "popularity_score": 71,
        "keywords": "mutiny, sailing, tyranny, south pacific, adventure"
    },
    {
        "title": "The Best Years of Our Lives",
        "release_year": 1946, "release_date": "1946-11-21",
        "runtime": 172, "director": "William Wyler",
        "plot_summary": "Three World War II veterans return home to small-town America and struggle to reintegrate into civilian life.",
        "country": "United States", "production_company": "Samuel Goldwyn Productions",
        "imdb_rating": 8.1, "rt_tomatometer": 97, "popularity_score": 78,
        "keywords": "world war ii, veterans, homecoming, ptsd, adjustment"
    },
    {
        "title": "A Streetcar Named Desire",
        "release_year": 1951, "release_date": "1951-09-18",
        "runtime": 122, "director": "Elia Kazan",
        "plot_summary": "A troubled Southern belle moves in with her sister and brutish brother-in-law in New Orleans, leading to explosive psychological conflict.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 8.0, "rt_tomatometer": 98, "popularity_score": 78,
        "keywords": "new orleans, mental illness, family conflict, desire, tragedy"
    },
    {
        "title": "On the Waterfront",
        "release_year": 1954, "release_date": "1954-06-22",
        "runtime": 108, "director": "Elia Kazan",
        "plot_summary": "A former boxer turned longshoreman must decide whether to testify against a corrupt union boss on the New Jersey docks.",
        "country": "United States", "production_company": "Columbia Pictures",
        "imdb_rating": 8.1, "rt_tomatometer": 98, "popularity_score": 79,
        "keywords": "corruption, dockworkers, union, conscience, redemption"
    },
    {
        "title": "Marty",
        "release_year": 1955, "release_date": "1955-04-11",
        "runtime": 90, "director": "Delbert Mann",
        "plot_summary": "A kind but lonely middle-aged butcher in the Bronx finds unexpected love at a dance, challenging his family's expectations.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 7.7, "rt_tomatometer": 88, "popularity_score": 68,
        "keywords": "loneliness, romance, family, working class, new york"
    },
    {
        "title": "The Apartment",
        "release_year": 1960, "release_date": "1960-06-15",
        "runtime": 125, "director": "Billy Wilder",
        "plot_summary": "A put-upon insurance clerk lets his bosses use his apartment for their extramarital affairs, a scheme that backfires when he falls in love.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 8.3, "rt_tomatometer": 93, "popularity_score": 80,
        "keywords": "office politics, romance, loneliness, comedy drama, new york"
    },
    {
        "title": "West Side Story",
        "release_year": 1961, "release_date": "1961-10-18",
        "runtime": 152, "director": "Robert Wise, Jerome Robbins",
        "plot_summary": "Two rival New York City street gangs clash, and a tragic love blossoms between a former Jet and a Puerto Rican girl.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 7.5, "rt_tomatometer": 93, "popularity_score": 76,
        "keywords": "musical, gangs, forbidden love, new york, tragedy"
    },
    {
        "title": "Tom Jones",
        "release_year": 1963, "release_date": "1963-10-06",
        "runtime": 128, "director": "Tony Richardson",
        "plot_summary": "A lusty young foundling navigates 18th-century England with wit, charm, and scandalous adventures in pursuit of his true love.",
        "country": "United Kingdom", "production_company": "United Artists",
        "imdb_rating": 7.5, "rt_tomatometer": 82, "popularity_score": 65,
        "keywords": "comedy, romance, period piece, adventure, scandal"
    },
    {
        "title": "In the Heat of the Night",
        "release_year": 1967, "release_date": "1967-08-02",
        "runtime": 110, "director": "Norman Jewison",
        "plot_summary": "A black detective from Philadelphia is reluctantly paired with a bigoted Southern police chief to solve a murder in Mississippi.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 7.9, "rt_tomatometer": 95, "popularity_score": 76,
        "keywords": "racial tension, murder mystery, southern, police, detective"
    },
    {
        "title": "Annie Hall",
        "release_year": 1977, "release_date": "1977-04-20",
        "runtime": 93, "director": "Woody Allen",
        "plot_summary": "A neurotic New York comedian reflects on his relationship with a quirky woman, exploring the complexities of modern love.",
        "country": "United States", "production_company": "United Artists",
        "imdb_rating": 8.0, "rt_tomatometer": 97, "popularity_score": 79,
        "keywords": "romantic comedy, new york, relationships, neurosis, nostalgia"
    },
    {
        "title": "Ordinary People",
        "release_year": 1980, "release_date": "1980-09-19",
        "runtime": 124, "director": "Robert Redford",
        "plot_summary": "A seemingly perfect upper-middle-class family unravels after the death of a son, confronting buried grief and guilt.",
        "country": "United States", "production_company": "Paramount Pictures",
        "imdb_rating": 7.7, "rt_tomatometer": 90, "popularity_score": 72,
        "keywords": "grief, family, therapy, guilt, mental health"
    },
    {
        "title": "Chariots of Fire",
        "release_year": 1981, "release_date": "1981-05-15",
        "runtime": 124, "director": "Hugh Hudson",
        "plot_summary": "Two British runners—a devout Scottish missionary and a Jewish Cambridge student—compete for Olympic gold in 1924 Paris.",
        "country": "United Kingdom", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 7.1, "rt_tomatometer": 81, "popularity_score": 70,
        "keywords": "olympics, running, faith, perseverance, 1920s"
    },
    {
        "title": "Out of Africa",
        "release_year": 1985, "release_date": "1985-12-20",
        "runtime": 161, "director": "Sydney Pollack",
        "plot_summary": "A wealthy Danish baroness and plantation owner in colonial Kenya falls in love with a free-spirited big-game hunter.",
        "country": "United States", "production_company": "Universal Pictures",
        "imdb_rating": 7.1, "rt_tomatometer": 63, "popularity_score": 69,
        "keywords": "africa, romance, colonialism, adventure, memoir"
    },
    {
        "title": "Shakespeare in Love",
        "release_year": 1998, "release_date": "1998-12-11",
        "runtime": 123, "director": "John Madden",
        "plot_summary": "A young William Shakespeare, suffering from writer's block, finds inspiration and passion after falling for a spirited noblewoman.",
        "country": "United States", "production_company": "Miramax",
        "imdb_rating": 7.1, "rt_tomatometer": 92, "popularity_score": 72,
        "keywords": "shakespeare, romance, theatre, elizabethan, comedy"
    },
    {
        "title": "The Artist",
        "release_year": 2011, "release_date": "2011-11-25",
        "runtime": 100, "director": "Michel Hazanavicius",
        "plot_summary": "A silent film star in 1920s Hollywood watches his career crumble with the advent of talkies while a rising starlet ascends.",
        "country": "France", "production_company": "StudioCanal",
        "imdb_rating": 7.6, "rt_tomatometer": 95, "popularity_score": 74,
        "keywords": "silent film, hollywood, fame, romance, 1920s"
    },
    {
        "title": "Argo",
        "release_year": 2012, "release_date": "2012-10-12",
        "runtime": 120, "director": "Ben Affleck",
        "plot_summary": "A CIA agent orchestrates a daring rescue of six American diplomats in Tehran by posing as a film crew scouting locations.",
        "country": "United States", "production_company": "Warner Bros. Pictures",
        "imdb_rating": 7.7, "rt_tomatometer": 96, "popularity_score": 80,
        "keywords": "cia, iran hostage crisis, rescue, disguise, historical thriller"
    },
    {
        "title": "Green Book",
        "release_year": 2018, "release_date": "2018-11-16",
        "runtime": 130, "director": "Peter Farrelly",
        "plot_summary": "A working-class Italian-American bouncer becomes the driver for an African American classical pianist on a concert tour through the Jim Crow South.",
        "country": "United States", "production_company": "Participant Media",
        "imdb_rating": 8.2, "rt_tomatometer": 78, "popularity_score": 84,
        "keywords": "racial segregation, friendship, road trip, 1960s, music"
    },
    {
        "title": "Cinema Paradiso",
        "release_year": 1988, "release_date": "1988-11-17",
        "runtime": 124, "director": "Giuseppe Tornatore",
        "plot_summary": "A successful film director recalls his childhood in a small Sicilian village, where a warm-hearted projectionist nurtured his love of cinema.",
        "country": "Italy", "production_company": "Miramax",
        "imdb_rating": 8.5, "rt_tomatometer": 90, "popularity_score": 82,
        "keywords": "nostalgia, cinema, childhood, friendship, italy"
    },
    {
        "title": "Life Is Beautiful",
        "release_year": 1997, "release_date": "1997-12-20",
        "runtime": 116, "director": "Roberto Benigni",
        "plot_summary": "A charming Jewish Italian father uses his imagination to shield his young son from the horrors of a Nazi concentration camp.",
        "country": "Italy", "production_company": "Miramax",
        "imdb_rating": 8.6, "rt_tomatometer": 81, "popularity_score": 85,
        "keywords": "holocaust, father-son, survival, love, imagination"
    },
    {
        "title": "Crouching Tiger, Hidden Dragon",
        "release_year": 2000, "release_date": "2000-12-08",
        "runtime": 120, "director": "Ang Lee",
        "plot_summary": "A legendary warrior in 19th-century China searches for a stolen sword while entangled in a web of love, honor, and martial arts rivalry.",
        "country": "China", "production_company": "Sony Pictures Classics",
        "imdb_rating": 7.8, "rt_tomatometer": 97, "popularity_score": 78,
        "keywords": "martial arts, wuxia, romance, honor, china"
    },
    {
        "title": "A Separation",
        "release_year": 2011, "release_date": "2011-03-16",
        "runtime": 123, "director": "Asghar Farhadi",
        "plot_summary": "A married couple in Tehran faces a difficult decision when their daughter's future hangs in the balance amid a contentious divorce.",
        "country": "Iran", "production_company": "Sony Pictures Classics",
        "imdb_rating": 8.3, "rt_tomatometer": 99, "popularity_score": 80,
        "keywords": "iran, divorce, family, morality, legal drama"
    },
    {
        "title": "The Great Beauty",
        "release_year": 2013, "release_date": "2013-05-21",
        "runtime": 141, "director": "Paolo Sorrentino",
        "plot_summary": "A aging writer in Rome drifts through a glittering world of decadent parties and intellectual circles, searching for meaning and beauty.",
        "country": "Italy", "production_company": "Medusa Film",
        "imdb_rating": 7.7, "rt_tomatometer": 91, "popularity_score": 75,
        "keywords": "rome, existentialism, art, decadence, reflection"
    },
    {
        "title": "Bicycle Thieves",
        "release_year": 1948, "release_date": "1948-11-24",
        "runtime": 89, "director": "Vittorio De Sica",
        "plot_summary": "A desperately poor father in postwar Rome searches the city for his stolen bicycle, on which his family's livelihood depends.",
        "country": "Italy", "production_company": "Ente Nazionale Industrie Cinematografiche",
        "imdb_rating": 8.3, "rt_tomatometer": 98, "popularity_score": 80,
        "keywords": "poverty, father-son, neorealism, rome, desperation"
    },
    {
        "title": "Seven Samurai",
        "release_year": 1954, "release_date": "1954-04-26",
        "runtime": 207, "director": "Akira Kurosawa",
        "plot_summary": "A village of farmers hires seven samurai warriors to defend them from a gang of bandits who plunder the harvest each year.",
        "country": "Japan", "production_company": "Toho",
        "imdb_rating": 8.6, "rt_tomatometer": 100, "popularity_score": 86,
        "keywords": "samurai, honor, sacrifice, battle, japan"
    },
    {
        "title": "Rashomon",
        "release_year": 1950, "release_date": "1950-08-26",
        "runtime": 88, "director": "Akira Kurosawa",
        "plot_summary": "Four conflicting accounts of a rape and murder in medieval Japan reveal the subjective nature of truth and memory.",
        "country": "Japan", "production_company": "Daiei Film",
        "imdb_rating": 8.2, "rt_tomatometer": 98, "popularity_score": 78,
        "keywords": "truth, memory, perspective, crime, medieval japan"
    },
    {
        "title": "Tokyo Story",
        "release_year": 1953, "release_date": "1953-11-03",
        "runtime": 136, "director": "Yasujirō Ozu",
        "plot_summary": "An elderly couple travels to Tokyo to visit their grown children, only to be met with indifference and neglect.",
        "country": "Japan", "production_company": "Shochiku",
        "imdb_rating": 8.2, "rt_tomatometer": 100, "popularity_score": 77,
        "keywords": "family, aging, generational gap, japan, post-war"
    },
    {
        "title": "The 400 Blows",
        "release_year": 1959, "release_date": "1959-06-03",
        "runtime": 99, "director": "François Truffaut",
        "plot_summary": "A misunderstood young boy in Paris, neglected by his parents and stifled by school, runs away and searches for freedom.",
        "country": "France", "production_company": "Les Films du Carrosse",
        "imdb_rating": 8.1, "rt_tomatometer": 99, "popularity_score": 79,
        "keywords": "childhood, rebellion, paris, coming of age, french new wave"
    },
    {
        "title": "Breathless",
        "release_year": 1960, "release_date": "1960-03-16",
        "runtime": 90, "director": "Jean-Luc Godard",
        "plot_summary": "A young car thief on the run from the police tries to convince his American girlfriend to run away to Italy with him.",
        "country": "France", "production_company": "Les Films Impéria",
        "imdb_rating": 7.7, "rt_tomatometer": 96, "popularity_score": 76,
        "keywords": "french new wave, crime, romance, paris, antihero"
    },
    {
        "title": "Persona",
        "release_year": 1966, "release_date": "1966-10-18",
        "runtime": 83, "director": "Ingmar Bergman",
        "plot_summary": "A nurse cares for a famous actress who has suddenly stopped speaking, leading to a profound and unsettling psychological confrontation.",
        "country": "Sweden", "production_company": "Svensk Filmindustri",
        "imdb_rating": 8.1, "rt_tomatometer": 92, "popularity_score": 78,
        "keywords": "identity, psychology, silence, surrealism, sweden"
    },
]

POSTER_URL = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600"
BANNER_URL = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=1400"
LANGUAGE = "English"

insert_sql = """
INSERT OR IGNORE INTO movies (
    title, poster_url, banner_url, release_year, release_date, genres, runtime,
    director, writers, cast, language, country, plot_summary, production_company,
    trailer_url, awards, imdb_rating, imdb_votes, imdb_url, rt_tomatometer,
    rt_audience_score, rt_consensus, rt_url, box_office_opening, box_office_domestic,
    box_office_international, box_office_worldwide, box_office_rank, keywords,
    popularity_score, franchise
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

genres = "Drama"

added = 0
skipped = 0

for m in movies:
    language = LANGUAGE
    if m["title"] in ("Cinema Paradiso", "Life Is Beautiful", "The Great Beauty", "Bicycle Thieves"):
        language = "Italian"
    elif m["title"] in ("Crouching Tiger, Hidden Dragon",):
        language = "Mandarin"
    elif m["title"] in ("A Separation",):
        language = "Persian"
    elif m["title"] in ("Seven Samurai", "Rashomon", "Tokyo Story"):
        language = "Japanese"
    elif m["title"] in ("The 400 Blows", "Breathless"):
        language = "French"
    elif m["title"] in ("Persona",):
        language = "Swedish"
    elif m["title"] in ("The Artist",):
        language = "English/French"

    if m["title"] in existing:
        skipped += 1
        continue

    cur.execute(insert_sql, (
        m["title"], POSTER_URL, BANNER_URL, m["release_year"], m["release_date"],
        genres, m["runtime"], m["director"], None, None, language,
        m["country"], m["plot_summary"], m["production_company"],
        None, None, m["imdb_rating"], None, None, m["rt_tomatometer"],
        None, None, None, None, None, None, None, None,
        m["keywords"], m["popularity_score"], None
    ))
    added += 1

conn.commit()
conn.close()

print(f"Added {added} new drama movies. Skipped {skipped} already in database.")
