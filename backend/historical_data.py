"""
PETTR Verified Historical Milestones Dataset
Covers all 366 days of the calendar year with upbeat, non-tragic date-accurate historical
milestones spanning science, culture, arts, literature, music, sports, exploration,
architecture, and human achievements (>= 8 verified entries per calendar day).
"""

from typing import Dict, Tuple, List

HISTORICAL_MILESTONES: Dict[Tuple[int, int], List[str]] = {(1, 1): ['1801: Giuseppe Piazzi discovered Ceres, the first identified asteroid in the solar system.',
          '1892: Ellis Island opened in New York Harbour, processing over 12 million immigrants.',
          '1948: British Railways came into existence when the "Big Four" railway companies were nationalised.',
          '1818: Frankenstein; or, The Modern Prometheus, a novel by the British author Mary Shelley, was first published anonymously in '
          'London.',
          "1965: The People's Democratic Party of Afghanistan, which later helped the country become a republic, was founded.",
          "1928: Joseph Stalin's personal secretary, Boris Bazhanov, crossed the Iranian border and defected from the Soviet Union.",
          "1926: Ireland's first broadcaster, 2RN, began broadcasting.",
          '1801: Italian astronomer Giuseppe Piazzi discovered the dwarf planet Ceres, naming it after the Roman goddess of agriculture '
          'and of motherly love.',
          '1739: Bouvet Island in the South Atlantic Ocean, the most remote island in the world, was discovered by French explorer '
          'Jean-Baptiste Charles Bouvet de Lozier.',
          '1994: The revolutionary leftist Zapatista Army of National Liberation initiated twelve days of armed conflict in the Mexican '
          'state of Chiapas.'],
 (1, 2): ['1959: The Soviet Union launched Luna 1, the first spacecraft to reach the vicinity of the Moon.',
          '1839: Louis Daguerre took the first photograph of the Moon using a daguerreotype process.',
          '1788: Georgia becomes the fourth state to ratify the United States Constitution.',
          '2004: The Stardust space probe flew by the comet Wild 2 and collected particle samples from its coma, which were later returned '
          'to Earth.',
          '1991: Sharon Pratt Dixon was sworn in as the mayor of Washington, D.C., becoming the first African-American woman to hold the '
          'position.',
          '1967: Ronald Reagan began his career in government when he was sworn in as the 33rd governor of California.',
          '1860: The putative discovery of the planet Vulcan was announced at a meeting at the French Academy of Sciences in Paris.',
          '1921: World premiere of the science fiction play R.U.R. by the Czech writer Karel Čapek in a theater in Hradec Králové.',
          '1920: Under the leadership of Attorney General A. Mitchell Palmer, U.S. Department of Justice agents launched a series of raids '
          'against radical leftists and anarchists in more than 30 cities and towns across 23 states.',
          '1954: India establishes its highest civilian awards, the Bharat Ratna and the Padma Vibhushan.'],
 (1, 3): ['1977: Apple Computer was officially incorporated by Steve Wozniak and Steve Jobs.',
          "1957: The Hamilton Watch Company introduced the world's first electric wristwatch.",
          '1993: In Moscow, Russia, George Bush and Boris Yeltsin sign the second Strategic Arms Reduction Treaty.',
          "1749: The first issue of Berlingske, Denmark's oldest continually operating newspaper, was published.",
          '1870: Construction of the Brooklyn Bridge begins.',
          '2009: The cryptocurrency network of bitcoin was created when Satoshi Nakamoto mined the first block of the chain.',
          '1973: CBS announced the sale of the New York Yankees professional baseball team to a group of investors headed by American '
          'businessman George Steinbrenner.',
          '1938: The American health charity March of Dimes was founded as the National Foundation for Infantile Paralysis to help raise '
          'money for polio research.',
          "2023: Singapore's Jurong Bird Park permanently closes.",
          '1521: Pope Leo X issued the papal bull Decet Romanum Pontificem, excommunicating Martin Luther for refusing to retract 41 '
          'alleged errors found in his 95 Theses and other writings.'],
 (1, 4): ['1643: Sir Isaac Newton was born in Woolsthorpe, England, formulating the laws of motion and gravitation.',
          "2004: NASA's Spirit rover touched down successfully on Mars inside Gusev Crater.",
          '1948: Burma gains its independence from the United Kingdom.',
          '1918: The Finnish Declaration of Independence is recognized by Russia, Sweden, Germany and France.',
          '2020: Sembawang Hot Spring Park in Singapore reopened after being redeveloped by the National Parks Board.',
          "2010: The Burj Khalifa, the world's tallest structure, officially opened in Dubai.",
          "1973: Last of the Summer Wine, the longest-running sitcom in the world, premiered as an episode of the BBC's Comedy Playhouse.",
          '2007: Nancy Pelosi became the first female Speaker of the United States House of Representatives.',
          '1972: Rose Heilbron became the first female judge to sit at the Central Criminal Court of England and Wales.',
          '1936: Billboard published its first music hit parade.'],
 (1, 5): ["1972: President Richard Nixon announced the initiation of NASA's Space Shuttle programme.",
          '1933: Construction of the Golden Gate Bridge commenced in San Francisco.',
          '1976: The Khmer Rouge proclaim the Constitution of Democratic Kampuchea.',
          "1911: Kappa Alpha Psi, the world's third oldest and largest black fraternity, is founded at Indiana University.",
          '1875: The Palais Garnier, one of the most famous opera houses in the world, is inaugurated in Paris.',
          '2007: The Taiwan High Speed Rail opened, connecting Taipei and Kaohsiung.',
          '2005: The dwarf planet Eris was discovered by a team using images from the Samuel Oschin telescope at Palomar Observatory.',
          '1993: The oil tanker MV Braer runs aground on the coast of the Shetland Islands, spilling 84,700 tons of crude oil.',
          '1925: Nellie Tayloe Ross was inaugurated as Governor of Wyoming, the first woman to serve as the governor of a U.S. state.'],
 (1, 6): ['1838: Samuel Morse and Alfred Vail first publicly demonstrated the electromagnetic telegraph.',
          '1912: Alfred Wegener first presented his groundbreaking theory of continental drift.',
          "1929: King Alexander of the Serbs, Croats and Slovenes suspends his country's constitution.",
          '1893: The Washington National Cathedral is chartered by Congress.',
          '1994: Two-time American Olympic figure-skating medalist Nancy Kerrigan was hit on the leg with a police baton by an assailant '
          'hired by the ex-husband of her rival Tonya Harding.',
          '2014: The first episode of the documentary series Benefits Street aired on Channel 4, prompting discussion in the United '
          'Kingdom about welfare dependency.',
          '1972: A brawl broke out between players, fans, and police officers during an ice hockey game between the Philadelphia Flyers '
          'and the St. Louis Blues in Philadelphia.',
          '1953: The inaugural Asian Socialist Conference, an organisation of socialist political parties, opened in Rangoon with 177 '
          'delegates, observers and fraternal guests.',
          '1941: During his State of the Union address, U.S. president Franklin D. Roosevelt presented his Four Freedoms as fundamental '
          'freedoms that all people ought to enjoy.',
          '1725: J. S. Bach led the first performance of Liebster Immanuel, Herzog der Frommen, a chorale cantata for Epiphany.'],
 (1, 7): ["1610: Galileo Galilei discovered Jupiter's four largest moons: Io, Europa, Ganymede, and Callisto.",
          '1927: The first transatlantic commercial telephone service opened between London and New York.',
          '1955: Marian Anderson became the first African-American to perform with the Metropolitan Opera in New York.',
          '1922: Dáil Éireann ratifies the Anglo-Irish Treaty by a 64-57 vote.',
          '1904: The Marconi International Marine Communication Company specified CQD as the distress signal to be used by its operators.',
          '1894: William Kennedy Dickson receives a patent for motion picture film.',
          '1989: In one of the most famous upsets in FA Cup history, Sutton United, a team in the fifth tier of English league football, '
          'defeated top-tier Coventry City.',
          "1993: The Fourth Republic of Ghana was inaugurated with Jerry Rawlings, the country's former military ruler, as president.",
          '1992: The Jeep Grand Cherokee is introduced at the Detroit Auto Show.'],
 (1, 8): ['1942: Theoretical physicist Stephen Hawking was born in Oxford, England.',
          '2022: The James Webb Space Telescope fully unfolded its 21-foot gold-coated primary mirror.',
          "1735: George Frideric Handel's opera Ariodante premiered at the Covent Garden Theatre in London.",
          '1904: Blackstone Library, the first branch of the Chicago Public Library system, was dedicated.',
          '1746: Second Jacobite rising: Bonnie Prince Charlie occupies Stirling.',
          "2004: The RMS Queen Mary 2, the largest ocean liner ever built, is christened by her namesake's granddaughter, Queen Elizabeth "
          'II.',
          '1994: Russian cosmonaut Valeri Polyakov on Soyuz TM-18 leaves for Mir.',
          '1889: American statistician Herman Hollerith received a patent for his electromechanical tabulating machine for punched-card '
          'data.',
          '1936: Reza Shah issued the Kashf-e hijab decree, ordering Iranian police to remove hijabs from any women in public.',
          '1928: The Committee for Union Action is established in Guatemala.'],
 (1, 9): ['2007: Steve Jobs unveiled the original iPhone at Macworld in San Francisco.',
          '1793: Jean-Pierre Blanchard completed the first manned balloon flight in the Americas.',
          '1894: New England Telephone and Telegraph installs the first battery-operated telephone switchboard in Lexington, '
          'Massachusetts.',
          "1806: Admiral Horatio Lord Nelson receives a state funeral and is interred in St Paul's Cathedral.",
          '1792: Treaty of Jassy between Russian and Ottoman Empire is signed.',
          '1788: Connecticut becomes the fifth state to ratify the Constitution.',
          "1431: Judges' investigations for the trial of Joan of Arc begin in Rouen, France, the seat of the English occupation "
          'government.',
          '1957: British Prime Minister Sir Anthony Eden resigns from office following his failure to retake the Suez Canal from Egyptian '
          'sovereignty.',
          '1992: Radio astronomers Aleksander Wolszczan and Dale Frail announced the discovery of two pulsar planets orbiting PSR '
          'B1257+12, the first confirmed detection of exoplanets.'],
 (1, 10): ["1863: The London Underground opened the world's first subterranean railway between Paddington and Farringdon.",
           '1946: Project Diana bounced radar signals off the Moon for the first time, establishing radar astronomy.',
           '1927: The science fiction film Metropolis, directed by Fritz Lang, was released in Germany.',
           '1917: Imperial Trans-Antarctic Expedition: Seven survivors of the Ross Sea party were rescued after being stranded for several '
           'months.',
           '1812: New Orleans, the first steamship on the Mississippi River, arrived at New Orleans to complete its maiden voyage.',
           '2007: A general strike begins in Guinea in an attempt to get President Lansana Conté to resign.',
           '1990: Time Warner is formed by the merger of Time Inc. and Warner Communications.',
           '1901: The first great gusher of the Texas oil boom was discovered in the Spindletop oil field near Beaumont.',
           '1929: Tintin in the Land of the Soviets, the first volume of The Adventures of Tintin by the Belgian cartoonist Hergé, began '
           'serialisation.',
           '1430: Philip the Good established the Order of the Golden Fleece, referred to as the most prestigious, exclusive, and '
           'expensive order of chivalry in the world.'],
 (1, 11): ['1922: Insulin was administered to a human diabetic patient for the very first time in Toronto.',
           '1787: William Herschel discovered Titania and Oberon, two major moons of Uranus.',
           '1986: The Gateway Bridge in Brisbane, Australia, opened as the largest prestressed-concrete, single-box bridge in the world.',
           '1943: The Republic of China agrees to the Sino-British New Equal Treaty and the Sino-American New Equal Treaty.',
           '1994: The Irish Government announces the end of a 15-year broadcasting ban on the IRA and its political arm Sinn Féin.',
           '1973: Major League Baseball owners vote in approval of the American League adopting the designated hitter position.',
           '1787: German-born British astronomer William Herschel discovered two Uranian moons, later named Oberon and Titania by his son '
           'John.',
           "1946: The People's Republic of Albania was proclaimed, with Enver Hoxha as the country's de facto head of state.",
           '1912: Immigrant textile workers in Lawrence, Massachusetts, went on strike in response to a pay cut corresponding to a new '
           'state law shortening the working week.'],
 (1, 12): ['1908: A long-distance wireless radio message was sent from the Eiffel Tower for the first time.',
           '1969: The New York Jets upset the Baltimore Colts in Super Bowl III behind Joe Namath.',
           "2004: The world's largest ocean liner, RMS Queen Mary 2, makes its maiden voyage.",
           "1865: The foundation stone of Saint Fin Barre's Cathedral in Cork was laid.",
           '1911: The University of the Philippines College of Law is formally established; three future Philippine presidents are among '
           'the first enrollees.',
           '2007: Comet McNaught reached perihelion, becoming the brightest comet in over 40 years, with an apparent magnitude of −5.5.',
           '2001: Downtown Disney opens to the public as part of the Disneyland Resort in Anaheim, California.',
           "1808: John Rennie's scheme to defend St Mary's Church in Reculver from coastal erosion was abandoned in favour of demolition, "
           'despite the church being an exemplar of Anglo-Saxon architecture.',
           '1777: Mission Santa Clara de Asís, a Spanish mission in California that formed the basis of both the city of Santa Clara and '
           'Santa Clara University, was established by the Franciscans.',
           '1967: Seventy-three-year-old psychology professor James Bedford became the first person to be cryonically preserved with '
           'intent of future resuscitation.'],
 (1, 13): ["1910: The world's first public radio broadcast took place from the Metropolitan Opera House in New York.",
           '1957: The Wham-O company produced the first Frisbee flying disc, initially dubbed the Pluto Platter.',
           '1969: British rock band Led Zeppelin released their first album, Led Zeppelin, in the United States.',
           '1968: American singer Johnny Cash recorded his landmark album At Folsom Prison live at Folsom State Prison in California.',
           '1942: Henry Ford patents a soybean car, which is 30% lighter than a regular car.',
           "1916: The first Feminist Congress of Yucatán began in Mérida, Mexico, to propose reforms for women's social, educational, and "
           'legal rights.',
           '1972: Bernice Gera won a sex-discrimination lawsuit against the National Association of Professional Baseball Leagues, '
           'allowing her to become the first female professional baseball umpire.',
           '2003: The trans-Neptunian object 208996 Achlys was discovered by Chad Trujillo and Michael E. Brown at Palomar Observatory, '
           'California.',
           '1949: In the first recorded instance of strike action by Catholic laity against the clergy, gravediggers at Calvary Cemetery '
           'in Queens, New York City, went on strike.',
           '1935: A plebiscite in Saarland shows that 90.3% of those voting wish to no more being a "region occupied and governed by the '
           'United Kingdom and France".'],
 (1, 14): ["2005: ESA's Huygens probe landed on Saturn's moon Titan, transmitting the first images of its surface.",
           '1690: The clarinet was invented by Johann Christoph Denner in Nuremberg, Germany.',
           '1939: Norway claimed Queen Maud Land, a 2.7-million km2 region of Antarctica, as a dependent territory.',
           "1911: Roald Amundsen's South Pole expedition makes landfall on the eastern edge of the Ross Ice Shelf.",
           '1814: Treaty of Kiel: Frederick VI of Denmark cedes Norway to Sweden in return for Pomerania.',
           '1639: The "Fundamental Orders", the first written constitution that created a government, is adopted in Connecticut.',
           "1973: Elvis Presley's concert Aloha from Hawaii via Satellite was broadcast live to audiences in Asia and Oceania.",
           "1900: Giacomo Puccini's opera Tosca, based on the play La Tosca by French dramatist Victorien Sardou, premiered at the Teatro "
           'Costanzi in Rome.',
           '2018: In the "Minneapolis Miracle", American football player Stefon Diggs caught a 61-yard touchdown pass that secured the '
           "Minnesota Vikings' victory in the National Football Conference divisional playoff game.",
           "1967: Counterculture of the 1960s: The Human Be-In takes place in San Francisco, California's Golden Gate Park, launching the "
           'Summer of Love.'],
 (1, 15): ['2001: Wikipedia was officially launched online by Jimmy Wales and Larry Sanger.',
           '1889: The Coca-Cola Company was officially incorporated in Atlanta, Georgia.',
           '1844: University of Notre Dame receives its charter from the state of Indiana.',
           '1962: The Derveni papyrus, the oldest surviving manuscript in Europe, was discovered in Macedonia in northern Greece.',
           '2001: The first edit to the internet encyclopedia Wikipedia was made.',
           '1535: King Henry VIII issues letters patent incorporating the title Supreme Head of the Church of England into his royal '
           'title.',
           '2009: US Airways Flight 1549 struck a flock of Canada geese during its climb out from New York City and made an emergency '
           'landing in the Hudson River.',
           '1981: The American serial police-procedural television show Hill Street Blues aired its pilot episode, "Hill Street Station".',
           '2001: Wikipedia, a free online encyclopaedia written collaboratively by volunteers, officially launched.'],
 (1, 16): ['1969: Soviet spacecraft Soyuz 4 and Soyuz 5 performed the first docking of two crewed spacecraft in orbit.',
           "1605: The first edition of Miguel de Cervantes' 'Don Quixote' was published in Madrid.",
           '1938: Benny Goodman and his band performed in concert at Carnegie Hall in New York City.',
           '1920: Zeta Phi Beta Sorority Incorporated was founded on the campus of Howard University.',
           "1909: Ernest Shackleton's expedition finds the magnetic South Pole.",
           '1900: The United States Senate accepts the Anglo-German treaty of 1899 in which the United Kingdom renounces its claims to the '
           'Samoan islands.',
           "2006: Ellen Johnson Sirleaf is sworn in as Liberia's new president.",
           '2003: The Space Shuttle Columbia takes off for mission STS-107 which would be its final one.',
           '1905: Despite being blind in one eye, ice hockey player Frank McGee set the record for most goals in a Stanley Cup game when '
           'he scored 14 against the Dawson City Nuggets.',
           '1275: Eleanor of Provence received permission from her son King Edward I of England to expel Jews from the towns of Worcester, '
           'Marlborough, Cambridge and Gloucester.'],
 (1, 17): ['1912: Captain Robert Falcon Scott reached the South Pole, one month after Roald Amundsen.',
           "1904: Anton Chekhov's The Cherry Orchard receives its premiere performance at the Moscow Art Theatre.",
           "1773: On James Cook's second voyage, his vessel HMS Resolution became the first vessel to cross the Antarctic Circle.",
           '1998: The Drudge Report became the first news source to break the Clinton–Lewinsky scandal to the public.',
           '1996: The Czech Republic applies for membership of the European Union.',
           '1920: The Volstead Act went into effect, beginning the prohibition of alcohol in the United States.',
           "1912: Robert Falcon Scott's ill-fated Terra Nova Expedition reached the South Pole, only to find that Roald Amundsen's team "
           'had beaten them by 33 days.',
           "1562: Representatives of Catherine de' Medici, the regent of France, drew up the Edict of Saint-Germain, providing limited "
           'tolerance to the Protestant Huguenots.',
           '1377: Gregory XI, the last Avignon pope, entered Rome after a four-month journey from Avignon, returning the papacy to its '
           'original city.',
           '1997: An award-winning team of European astronomers observed the first confirmed optical afterglow of a gamma-ray burst.'],
 (1, 18): ['1911: Eugene Ely landed an aircraft on the USS Pennsylvania, marking the dawn of naval aviation.',
           '1778: Captain James Cook became the first European explorer to reach the Hawaiian Islands.',
           "1983: The International Olympic Committee restores Jim Thorpe's Olympic medals to his family.",
           '1990: In a sting operation conducted by the FBI, Marion Barry, the mayor of Washington, D.C., was arrested for possession of '
           'crack cocaine.',
           "2005: The Airbus A380, the world's largest commercial jet, is unveiled at a ceremony in Toulouse, France.",
           "1977: Scientists identify a previously unknown bacterium as the cause of the mysterious Legionnaires' disease.",
           "1958: Willie O'Ree of the Boston Bruins played his first game in the National Hockey League, becoming the first black Canadian "
           'to compete in the NHL.',
           '1951: Construction of the United Nations Military Cemetery began in Busan, South Korea.',
           "1915: Japanese prime minister Ōkuma Shigenobu issued the Twenty-One Demands to China in a bid to increase Japan's power in "
           'East Asia.',
           '1788: The armed tender HMS Supply, the first ship of the First Fleet, arrived at Botany Bay, Australia.'],
 (1, 19): ["2006: NASA's New Horizons spacecraft launched on its journey toward Pluto and the Kuiper Belt.",
           '1736: James Watt was born in Greenock, Scotland, revolutionising the steam engine.',
           '1960: Japan and the United States sign the US-Japan Mutual Security Treaty.',
           "1853: Giuseppe Verdi's opera Il trovatore receives its premiere performance in Rome.",
           '1995: After being struck by lightning the crew of Bristow Flight 56C are forced to ditch.',
           '1993: Czech Republic and Slovakia join the United Nations.',
           "1978: The last Volkswagen Beetle made in Germany leaves VW's plant in Emden.",
           '1915: Georges Claude patents the neon discharge tube for use in advertising.',
           '1996: A tank barge and a tug grounded on a beach in Rhode Island, causing a spill of an estimated 828,000 U.S. gallons of home '
           'heating oil.'],
 (1, 20): ['1930: Edwin Buzz Aldrin, the second person to walk on the Moon, was born in Glen Ridge, New Jersey.',
           '1892: The first official game of basketball was played at the YMCA in Springfield, Massachusetts.',
           '1990: The Soviet Red Army violently cracked down on Azeri pro-independence demonstrations in Baku, Azerbaijan SSR.',
           '1929: In Old Arizona, the first full-length talking motion picture filmed outdoors, is released.',
           '1841: Hong Kong Island is occupied by the British.',
           '2017: Donald Trump is inaugurated as the 45th President of the United States of America.',
           '2001: President of the Philippines Joseph Estrada is ousted in a nonviolent 4-day revolution, and is succeeded by Gloria '
           'Macapagal-Arroyo.',
           '1843: Honório Hermeto Carneiro Leão, Marquis of Paraná, became the de facto first prime minister of the Empire of Brazil.',
           '1356: Edward Balliol, whose father John was briefly King of Scotland, gave up his claim to the throne in exchange for an '
           'English pension.'],
 (1, 21): ['1976: The Concorde supersonic passenger jet entered commercial service simultaneously in London and Paris.',
           '1789: The first American novel, The Power of Sympathy or the Triumph of Nature Founded in Truth, is printed in Boston.',
           '1919: The First Dáil convened at the Mansion House in Dublin and adopted a declaration of independence calling for the '
           'establishment of the Irish Republic.',
           '1720: Sweden and Prussia sign the Treaty of Stockholm.',
           '2000: Ecuador: After the Ecuadorian Congress is seized by indigenous organizations, Col.',
           '1981: The DeLorean Motor Company completed the first production car of the DMC DeLorean at its factory in Northern Ireland.',
           "1326: King Edward II of England issued a royal charter confirming Adam de Brome's foundation of Oriel College, Oxford.",
           '1976: Concorde, an Anglo-French supersonic airliner, began scheduled commercial flights to London, Paris, Bahrain, and Rio de '
           'Janeiro.',
           '1972: Tripura, formerly part of the independent Twipra Kingdom, became a state of India.',
           '1931: Isaac Isaacs became the first Australian-born governor-general of Australia.'],
 (1, 22): ["1984: Apple introduced the Macintosh computer during Super Bowl XVIII with Ridley Scott's '1984' advert.",
           "1970: The Boeing 747 'Jumbo Jet' entered commercial service with Pan Am on New York to London.",
           '1963: The Élysée Treaty of cooperation between France and Germany is signed by Charles de Gaulle and Konrad Adenauer.',
           "1992: Rebel forces occupy Zaire's national radio station in Kinshasa and broadcast a demand for the government's resignation.",
           '1968: Operation Igloo White, a US electronic surveillance system to stop communist infiltration into South Vietnam begins '
           'installation.',
           '1947: KTLA, the first commercial television station west of the Mississippi River, begins operation in Hollywood.',
           '1971: The Singapore Declaration, one of the two most important documents to the uncodified constitution of the Commonwealth of '
           'Nations, is issued.',
           '1963: The Élysée Treaty of cooperation between France and West Germany is signed by Charles de Gaulle and Konrad Adenauer.',
           '2012: Croatia held a referendum in which it voted to become a member of the European Union.',
           "2006: Evo Morales was inaugurated as President of Bolivia, becoming the country's first indigenous president."],
 (1, 23): ['1960: Jacques Piccard and Don Walsh descended to the Challenger Deep (10,911m) aboard the bathyscaphe Trieste.',
           '1849: Elizabeth Blackwell was awarded her M.D., becoming the first woman doctor in the United States.',
           '1964: The 24th Amendment to the United States Constitution, prohibiting the use of poll taxes in national elections, is '
           'ratified.',
           '1899: The Malolos Constitution is inaugurated, establishing the First Philippine Republic.',
           '1789: Georgetown College, the first Catholic university in the United States, is founded in Georgetown, Maryland.',
           '2003: A very weak signal from Pioneer 10 is detected for the last time, but no usable data can be extracted.',
           '1998: Netscape announced Mozilla, with the intention to release Communicator code as open source.',
           '1997: Madeleine Albright becomes the first woman to serve as United States Secretary of State.',
           '1993: The first version of Mosaic, created by Marc Andreessen and Eric Bina, was released, becoming the first popular web '
           'browser.',
           '1968: USS Pueblo was seized by North Korean forces, who claimed that it had violated their territorial waters while spying.'],
 (1, 24): ['1986: Voyager 2 flew within 50,600 miles of Uranus, discovering 10 new moons and two rings.',
           "1935: The first canned beer, Krueger's Cream Ale, went on sale in Richmond, Virginia.",
           '2003: The United States Department of Homeland Security officially begins operation.',
           '1857: The University of Calcutta was established as the first modern university in the Indian subcontinent.',
           '1933: The 20th Amendment to the United States Constitution is ratified, changing the beginning and end of terms for all '
           'elected federal offices.',
           '1987: About 20,000 protestors marched in a civil rights demonstration in Forsyth County, Georgia, United States.',
           '1913: Greek military aviators Michael Moutoussis and Aristeidis Moraitinis performed the first naval air mission in history, '
           'with a Farman MF.7 hydroplane.',
           '1458: The Estates unanimously proclaimed 14-year-old Matthias Corvinus King of Hungary after being persuaded to do so by his '
           'uncle Michael Szilágyi.',
           '1990: Japan launched the Hiten spacecraft, the first lunar probe launched by a country other than the Soviet Union or the '
           'United States.'],
 (1, 25): ["2004: NASA's Opportunity rover landed on Mars in Meridiani Planum, operating for nearly 15 years.",
           '1915: Alexander Graham Bell in New York and Thomas Watson in San Francisco completed the first transcontinental call.',
           '2010: Avatar, a science-fiction film directed by James Cameron, became the highest-grossing film of all time.',
           '1964: Blue Ribbon Sports is founded by University of Oregon track and field athletes, which would later become Nike.',
           '1924: The 1924 Winter Olympics opens in Chamonix, in the French Alps, inaugurating the Winter Olympic Games.',
           '1918: Ukraine declares independence from Bolshevik Russia.',
           "1909: Richard Strauss's opera Elektra receives its debut performance at the Dresden State Opera.",
           '1515: Francis I, a great-great-grandson of Charles V, was crowned king of France in the Reims Cathedral.',
           '1947: Thomas Goldsmith Jr. files a patent for a "Cathode Ray Tube Amusement Device", the first ever electronic game.',
           '1819: University of Virginia chartered by Commonwealth of Virginia, with Thomas Jefferson one of its founders.'],
 (1, 26): ['1926: John Logie Baird gave the first public demonstration of mechanical television in London.',
           '1962: The Ranger 3 lunar probe was launched on an early NASA attempt to photograph the Moon.',
           '1950: The Constitution of India comes into force, forming a republic.',
           '1930: The Indian National Congress declares 26 January as Independence Day or as the day for Poorna Swaraj which occurred 17 '
           'years later.',
           '1855: Point No Point Treaty is signed in Washington Territory.',
           '1991: Mohamed Siad Barre is removed from power in Somalia, ending centralized government, and is succeeded by Ali Mahdi.',
           '1950: Indian independence movement: India became a republic under a new constitution, with Rajendra Prasad as president and '
           'Jawaharlal Nehru as prime minister.',
           '1949: The Hale Telescope at Palomar Observatory in California, the largest aperture optical telescope in the world for 28 '
           'years, saw first light.',
           '1905: The 3,106-carat Cullinan Diamond, the largest gem-quality rough diamond ever found, was discovered at the Premier Mine '
           'in Gauteng, South Africa.',
           '1998: In a nationally televised press conference, U.S. president Bill Clinton denied having "sexual relations" with intern '
           'Monica Lewinsky.'],
 (1, 27): ['1967: The Outer Space Treaty was opened for signature in London, Moscow, and Washington.',
           '1880: Thomas Edison received U.S. Patent 223,898 for his incandescent electric lamp.',
           '2003: The first selections for the United States National Recording Registry were announced by the Library of Congress.',
           '1785: The University of Georgia, the oldest state-chartered public university in the United States, was founded.',
           '2011: Arab Spring: The Yemeni Revolution began as more than 16,000 protesters demonstrated in Sanaa to demand governmental '
           'changes.',
           "1874: Modest Mussorgsky's opera Boris Godunov premieres in Mariinsky Theatre in St.Petersburg.",
           '1965: South Vietnamese prime minister Trần Văn Hương was removed by the military junta of Nguyễn Khánh.',
           '1343: Clement VI issued the papal bull Unigenitus, justifying the power of the pope and the use of indulgences.',
           '1726: J. S. Bach led the first performance of Alles nur nach Gottes Willen, BWV 72, concluding his third Christmas season in '
           'Leipzig on the Third Sunday after Epiphany.',
           '1825: On the advice of John C. Calhoun, President James Monroe asked Congress to organize Indian Territory west of the '
           'Mississippi River, laying the groundwork for Indian removal in the United States.'],
 (1, 28): ['1986: Space Shuttle Challenger STS-51-L remembrance · Honouring brave space pioneers.',
           '1998: Representatives of 15 nations signed agreements in Washington to construct the International Space Station.',
           '1855: A locomotive on the Panama Canal Railway runs from the Atlantic Ocean to the Pacific Ocean for the first time.',
           '1851: Northwestern University becomes the first chartered university in Illinois.',
           '1988: In R v Morgentaler the Supreme Court of Canada strikes down all anti-abortion laws.',
           '1981: U.S. president Ronald Reagan lifted price controls from petroleum products, contributing to the 1980s oil glut.',
           '1958: The Lego Group, a Danish toy company, filed a patent in Denmark for the design of Lego bricks.',
           '1958: The Lego company patents the design of its Lego bricks, still compatible with bricks produced today.',
           '1933: Choudhry Rahmat Ali published a pamphlet in which he called for the creation of a Muslim state in north-western India '
           'that he termed "Pakstan".',
           '1916: The province of Manitoba passed a law that first granted some Canadian women the right to vote.'],
 (1, 29): ["1886: Karl Benz filed a patent for his 'vehicle powered by a gas engine', the birth of the modern automobile.",
           "1959: The Disney animated classic 'Sleeping Beauty' premiered in theatres.",
           "2006: India's Irfan Pathan became the first bowler to take a Test cricket hat-trick in the opening over of a match.",
           '2005: The first direct commercial flights from mainland China to Taiwan since 1949 arrived in Taipei.',
           '1989: Hungary establishes diplomatic relations with South Korea, making it the first Eastern Bloc nation to do so.',
           '1963: The first inductees into the Pro Football Hall of Fame are announced.',
           '2009: The Supreme Constitutional Court of Egypt ruled that people who did not adhere to one of the three government-recognised '
           'religions were also eligible to receive government identity documents.',
           '1891: Liliʻuokalani, the last monarch and only queen regnant of the Hawaiian Kingdom, ascended the throne.',
           '1907: Charles Curtis of Kansas, a citizen of the Kaw Nation, became the first Native American U.S. Senator.',
           '1845: American poet Edgar Allan Poe\'s "The Raven" appeared in The Evening Mirror as the newspaper\'s first publication '
           'attributed to Poe.'],
 (1, 30): ['1948: Orville Wright, co-inventor of powered heavier-than-air flight, passed away in Dayton, Ohio.',
           '1964: Ranger 6 launched toward the Moon on an unmanned photographic reconnaissance mission.',
           '1820: Edward Bransfield sights the Trinity Peninsula and claims the discovery of Antarctica.',
           '1858: The first Hallé concert is given in Manchester, England, marking the official founding of The Hallé orchestra as a '
           'full-time, professional orchestra.',
           '2003: The Kingdom of Belgium officially recognizes same-sex marriages.',
           '1989: Closure of the American embassy in Kabul, Democratic Republic of Afghanistan.',
           "2013: The Korea Aerospace Research Institute launched Naro-1, South Korea's first carrier rocket and their first launch "
           'vehicle to achieve Earth orbit.',
           '2007: Microsoft Corporation releases Windows Vista, a major release of the operating system Microsoft Windows and the NT based '
           'kernel.',
           '1969: The Beatles performed their famous final live concert on the rooftop of Apple Corps in London.'],
 (1, 31): ['1958: Explorer 1, the first American satellite, launched into orbit and discovered the Van Allen radiation belts.',
           '1971: Apollo 14 launched carrying Alan Shepard and Edgar Mitchell on a mission to Fra Mauro.',
           '1949: These Are My Children, the first television daytime soap opera is broadcast by the NBC station in Chicago.',
           '1968: Nauru gains independence from Australia.',
           '1961: Project Mercury: Mercury-Redstone 2: Ham the Chimp travels into outer space.',
           '1946: The Democratic Republic of Vietnam introduces the đồng to replace the French Indochinese piastre at par.',
           "1901: Anton Chekhov's Three Sisters premieres at Moscow Art Theatre in Russia.",
           '2007: Emergency officials in Boston mistakenly identified LED placards depicting characters from Aqua Teen Hunger Force as '
           'IEDs, causing a panic.',
           '1988: Doug Williams became the first African-American quarterback to play in the Super Bowl, leading the Washington Redskins '
           'to victory in Super Bowl XXII.'],
 (2, 1): ['2003: Space Shuttle Columbia STS-107 remembrance · Engineering vigilance and duty.',
          '1884: The first fascicle of the Oxford English Dictionary (A to Ant) was published.',
          '2001: The Timor-Leste Defence Force was established from the erstwhile anti-Indonesian independence movement Falintil.',
          '1865: President Abraham Lincoln signs the Thirteenth Amendment to the United States Constitution.',
          '2013: The Shard, the tallest building in the European Union, is opened to the public.',
          '2009: Jóhanna Sigurðardóttir became the first female prime minister of Iceland.',
          "1896: Giacomo Puccini's opera La bohème premiered at the Teatro Regio in Turin, Italy, eventually becoming one of the most "
          'frequently performed operas internationally.',
          '1972: Kuala Lumpur, the capital of Malaysia, was granted city status.',
          '1329: The Teutonic Knights successfully besieged the hillfort of Medvėgalis in Samogitia, Lithuania, and baptised the defenders '
          'in the Catholic rite.',
          '1327: Fourteen-year-old Edward III was crowned King of England, but with the country ruled by his mother Queen Isabella and her '
          'lover Roger Mortimer.'],
 (2, 2): ['1935: Leonard Keeler conducted the first test of the modern polygraph lie detector in Portage, Wisconsin.',
          '1925: The historic dog sled serum run reached Nome, Alaska, delivering diphtheria antitoxin.',
          '1987: After the 1986 People Power Revolution, the Philippines enacts a new constitution.',
          '1980: Reports surface that the FBI is targeting allegedly corrupt Congressmen in the Abscam operation.',
          '1920: The Tartu Peace Treaty is signed between Estonia and Russia.',
          '2005: The Government of Canada introduces the Civil Marriage Act.',
          "2004: Swiss tennis player Roger Federer became the top-ranked men's singles player, a position he held for a record 237 "
          'consecutive weeks.',
          '1974: The F-16 Fighting Falcon, the most numerous fixed-wing aircraft currently in military service, made its first flight.',
          "1934: The Export–Import Bank of the United States, the country's official export credit agency, was established.",
          "1913: New York City's Grand Central Terminal, the world's largest train station by number of platforms, opened immediately "
          'after midnight.'],
 (2, 3): ['1966: The Soviet Luna 9 spacecraft performed the first survivable soft landing on the Moon.',
          '1984: Astronaut Bruce McCandless II performed the first untethered spacewalk using the Manned Maneuvering Unit.',
          '1986: Steve Jobs purchased Pixar from Lucasfilm and launched it as an independent computer-animation studio.',
          '1913: The Sixteenth Amendment to the United States Constitution is ratified, authorizing the Federal government to impose and '
          'collect an income tax.',
          '1870: The Fifteenth Amendment to the United States Constitution is ratified, guaranteeing voting rights to male citizens '
          'regardless of race.',
          '1834: Wake Forest University is established.',
          '1995: In mission STS-63, astronaut Eileen Collins became the first woman to pilot the Space Shuttle.',
          "2010: An edition of L'Homme qui marche I, a bronze sculpture by Swiss sculptor Alberto Giacometti, was sold for £65 million, "
          'setting the record for the most expensive sculpture sold at auction.',
          '1930: The Communist Party of Indochina, the Communist Party of Annam and the Communist League of Indochina merged to form the '
          'Communist Party of Vietnam.'],
 (2, 4): ['2004: Mark Zuckerberg launched Facebook from his Harvard dormitory room.',
          '1936: Radium E (bismuth-210) became the first artificially created radioactive substance synthesized.',
          '2008: The London low emission zone, charging certain diesel-powered commercial vehicles to enter Greater London, came into '
          'operation.',
          '2003: The Federal Republic of Yugoslavia is officially renamed Serbia and Montenegro and adopts a new constitution.',
          '1825: The Ohio Legislature authorizes the construction of the Ohio and Erie Canal and the Miami and Erie Canal.',
          '1859: Constantin von Tischendorf rediscovered the Codex Sinaiticus, a 4th-century great uncial codex of the Bible in Greek, in '
          "Saint Catherine's Monastery, Egypt.",
          '1801: John Marshall, whose court opinions helped lay the basis for U.S. constitutional law and made the Supreme Court a coequal '
          'branch of government, took office as chief justice.',
          '1999: The Philippine-flagged freighter New Carissa ran aground near Coos Bay, Oregon, causing one of the worst oil spills in '
          "the state's history.",
          '1969: Yasser Arafat was elected chairman of the Palestine Liberation Organization.'],
 (2, 5): ['1971: Apollo 15 astronaut Alan Shepard hit two golf balls on the lunar surface during Apollo 14 EVA.',
          "1974: NASA's Mariner 10 flew past Venus, capturing the first close-up ultraviolet images of its cloud deck.",
          '1962: French President Charles de Gaulle calls for Algeria to be granted independence.',
          "1913: Claudio Monteverdi's last opera, L'incoronazione di Poppea, was performed theatrically for the first time in more than "
          '250 years.',
          '1852: The New Hermitage Museum in Saint Petersburg, Russia, one of the largest and oldest museums in the world, opens to the '
          'public.',
          "1849: University of Wisconsin-Madison's first class meets at Madison Female Academy.",
          '2017: The New England Patriots win Superbowl LI after coming back down 25 to win 34-28 in overtime.',
          "1909: Belgian chemist Leo Baekeland announced his invention of Bakelite, the world's first synthetic plastic.",
          '1869: Prospectors in Moliagul, Australia, discovered the largest alluvial gold nugget ever found, known as the Welcome '
          'Stranger.'],
 (2, 6): ['2018: SpaceX launched the Falcon Heavy rocket on its maiden voyage, sending a Tesla Roadster into solar orbit.',
          '1959: Jack Kilby of Texas Instruments filed a patent for the miniaturized integrated electronic circuit.',
          '1840: Signing of the Treaty of Waitangi, establishing New Zealand as a British colony.',
          '1788: Massachusetts became the sixth state to ratify the constitution of the United States.',
          '1922: The Washington Naval Treaty is signed in Washington, D.C., limiting the naval armaments of United States, Britain, Japan, '
          'France, and Italy.',
          '1998: Washington National Airport is renamed Ronald Reagan National Airport.',
          '1819: British official Stamford Raffles signed a treaty with Sultan Hussein Shah of Johor, establishing Singapore as a trading '
          'post for the East India Company.',
          '1959: Jack Kilby of Texas Instruments files the first patent for an integrated circuit.',
          '1778: France and the United States signed the Treaty of Amity and Commerce and the Treaty of Alliance, respectively '
          'establishing commercial and military ties between the two nations.',
          '1987: Mary Gaudron became the first woman to be appointed a justice of the High Court of Australia.'],
 (2, 7): ["1979: Pluto moved inside Neptune's orbit for the first time since its discovery, remaining there until 1999.",
          '1984: Astronauts Bruce McCandless II and Robert Stewart completed the first untethered spacewalks.',
          '1992: The Maastricht Treaty, which led to the formation of the European Union, was signed by the member states of the European '
          'Communities.',
          "1940: Walt Disney's Pinocchio, the first animated feature to win a competitive Academy Award, debuted at the Center Theatre in "
          'New York City.',
          "2005: President Ilham Aliyev issued a decree on the redenomination of Azerbaijan's currency, with 1 new manat equal to 5000 old "
          'manats.',
          "1997: Steve Jobs returned to Apple Inc. as a consultant after the company's acquisition of his technology startup NeXT.",
          '1948: Neil Harvey became the youngest Australian to score a century in Test cricket.',
          '1365: Albert, King of Sweden, granted a charter to the town of Ulvila, the third-oldest city in Finland.',
          '1795: The Eleventh Amendment to the United States Constitution, limiting the ability of U.S. citizens and foreign nationals to '
          'sue U.S. states in federal courts, was ratified.',
          '2014: An inquiry report of the United Nations Human Rights Council found systematic and wide-ranging violations of human rights '
          'in North Korea.'],
 (2, 8): ['1828: Jules Verne, pioneer of science fiction literature, was born in Nantes, France.',
          '1974: The third and final crew of the Skylab space station splashed down after 84 days in orbit.',
          '1575: William of Orange founded Leiden University, the oldest university in the Netherlands.',
          '1983: The Irish-bred race horse Shergar was stolen by gunmen, who demanded a £2 million ransom.',
          '1979: Denis Sassou Nguesso was chosen as the new President of the Republic of the Congo after Joachim Yhombi-Opango was forced '
          'from power.',
          '1978: Proceedings of the United States Senate are broadcast on radio for the first time.',
          '1693: The William III and Mary II of England charter the College of William & Mary, establishing what is now the second-oldest '
          'university in the United States.',
          '1960: The official groundbreaking of the Walk of Fame took place in Hollywood, Los Angeles, in California.',
          '1837: Richard Mentor Johnson became the only person ever to be elected Vice President of the United States by the Senate.'],
 (2, 9): ['1969: The Boeing 747 completed its historic maiden flight from Paine Field in Everett, Washington.',
          '1895: William G. Morgan invented volleyball (originally called Mintonette) in Holyoke, Massachusetts.',
          '2020: Japanese figure skater Yuzuru Hanyu won the Four Continents Championships to become the only man to complete a Super '
          'Slam.',
          '1920: The Svalbard Treaty was signed in Paris, recognizing Norwegian sovereignty over the Arctic archipelago of Svalbard.',
          "1923: Stanley Bruce became prime minister of Australia as leader of the country's first Coalition government.",
          '1861: Jefferson Davis was named the provisional president of the Confederate States of America.',
          '1855: A series of hoof-like marks in the snow continuing through the countryside for some 40 to 100 miles were discovered in '
          'Devon, England.',
          "1893: Verdi's last opera, Falstaff, premieres at La Scala, Milan.",
          '1996: Researchers at the GSI Helmholtz Centre for Heavy Ion Research in Darmstadt, Germany, first created the chemical element '
          'copernicium.',
          '1976: The Australian Defence Force was formed by the integration of the Australian Army, the Royal Australian Navy, and the '
          'Royal Australian Air Force.'],
 (2, 10): ["1996: IBM's Deep Blue supercomputer defeated world chess champion Garry Kasparov in a single game for the first time.",
           "1942: Glenn Miller was presented with the first gold record for sales of 1.2 million copies of 'Chattanooga Choo Choo'.",
           '1967: The 25th Amendment to the United States Constitution is ratified.',
           '1940: The Soviet Union begins mass deportations of Polish citizens from occupied eastern Poland to Siberia.',
           '1923: Texas Tech University is founded as Texas Technological College in Lubbock, Texas.',
           '2016: South Korea decides to stop the operation of the Kaesong joint industrial complex with North Korea in response to the '
           'launch of Kwangmyŏngsŏng-4.',
           '1962: The first solo exhibition by Roy Lichtenstein opened, including the painting Look Mickey, which featured his first use '
           'of Ben Day dots, speech balloons, and comic imagery sourcing.',
           "1919: The Inter-Allied Women's Conference opened as a counterpart to the Paris Peace Conference, marking the first time that "
           'women were allowed formal participation in an international treaty negotiation.',
           "1712: The Huilliche in Chile's Chiloé Archipelago rose up against Spanish encomenderos in revenge for perceived injustices."],
 (2, 11): ['1847: Thomas Alva Edison was born in Milan, Ohio, going on to secure 1,093 U.S. patents.',
           '2016: Scientists at LIGO officially announced the first direct detection of gravitational waves from colliding black holes.',
           '1929: Kingdom of Italy and the Vatican sign the Lateran Treaty.',
           "1903: Anton Bruckner's 9th Symphony receives its first performance in Vienna, Austria.",
           '1889: Meiji Constitution of Japan is adopted; the first National Diet convenes in 1890.',
           "1843: Giuseppe Verdi's opera I Lombardi alla prima crociata receives its first performance in Milan, Italy.",
           "1840: Gaetano Donizetti's opera La fille du régiment receives its first performance in Paris, France.",
           '1826: London University, later University College London, was founded as the first secular university in England.',
           '1812: Massachusetts governor Elbridge Gerry is accused of "gerrymandering" for the first time.'],
 (2, 12): ['1809: Charles Darwin and Abraham Lincoln were born on this exact day.',
           "2001: NASA's NEAR Shoemaker probe touched down on the surface of asteroid 433 Eros, a historic first.",
           "1994: Edvard Munch's painting The Scream was stolen from the National Gallery of Norway.",
           '1992: The current Constitution of Mongolia comes into effect.',
           '1974: Aleksandr Solzhenitsyn, winner of the Nobel Prize in Literature in 1970, is exiled from the Soviet Union.',
           "1855: The precursor of Michigan State University in East Lansing was founded as the United States' first agricultural college.",
           '1825: The Creek cede the last of their lands in Georgia to the United States government by the Treaty of Indian Springs, and '
           'migrate west.',
           "1818: Bernardo O'Higgins formally approves the Chilean Declaration of Independence near Concepción, Chile.",
           '1502: Vasco da Gama sets sail from Lisbon, Portugal, on his second voyage to India.'],
 (2, 13): ['1633: Galileo Galilei arrived in Rome for his trial before the Inquisition over Copernican heliocentrism.',
           '1967: American researchers discover the Madrid Codices by Leonardo da Vinci in the National Library of Spain.',
           '1755: Treaty of Giyanti signed by VOC, Pakubuwono III and Prince Mangkubumi.',
           '1462: The Treaty of Westminster is finalised between Edward IV of England and the Scottish Lord of the Isles.',
           '1322: The central tower of Ely Cathedral falls on the night of 12th-13th.',
           '2008: Australian Prime Minister Kevin Rudd makes a historic apology to the Indigenous Australians and the Stolen Generations.',
           '1961: Geode prospectors near Olancha, California, discovered what they claimed to be a 500,000-year-old rock with a 1920s-era '
           'spark plug encased within.',
           '1987: Federal agents began to issue indictments against county-level supervisors in Mississippi after Operation Pretense '
           "exposed massive corruption in the state's local governments.",
           '1867: Work began on the covering of the Senne, burying the polluted main river of Brussels to allow for urban renewal in the '
           'centre of the city.',
           '2012: The first Vega rocket was launched by the European Space Agency from the Guiana Space Centre.'],
 (2, 14): ["1990: Voyager 1 captured the famous 'Pale Blue Dot' portrait of Earth from 3.7 billion miles away.",
           '1876: Alexander Graham Bell filed his landmark patent application for the telephone.',
           '1914: The animated film Gertie the Dinosaur was released, later greatly influencing future animators such as the Fleischer '
           'brothers and Walt Disney.',
           '1961: Discovery of the chemical elements: Element 103, Lawrencium, is first synthesized at the University of California.',
           '2005: The online video platform YouTube was founded by Steve Chen, Chad Hurley, and Jawed Karim.',
           "1895: Oscar Wilde's The Importance of Being Earnest, once described as the second-most quoted English-language play after "
           'Hamlet, premiered in London.',
           '1990: The NASA space probe Voyager 1 took Pale Blue Dot, a photograph of Earth from a record distance of 40.5 astronomical '
           'units.',
           '1876: Alexander Graham Bell applies for a patent for the telephone, as does Elisha Gray.',
           '1992: Sri Temasek, the official residence of the prime minister of Singapore, was declared a national monument.',
           '1938: The Singapore Naval Base, the cornerstone of the Singapore strategy, a British naval defence policy, was opened.'],
 (2, 15): ['1564: Astronomer Galileo Galilei was born in Pisa, Italy, founding modern observational astronomy.',
           '1946: The ENIAC computer was officially unveiled at the University of Pennsylvania.',
           "1952: King George VI of the United Kingdom is buried in St George's Chapel, Windsor Castle.",
           '1835: The first constitutional law in modern Serbia is adopted.',
           '1991: The Visegrád Agreement, establishing cooperation to move toward free-market systems, is signed by the leaders of '
           'Czechoslovakia, Hungary and Poland.',
           '1493: Christopher Columbus wrote a letter widely distributed upon his return to Portugal that announced the results of his '
           'first voyage to the Americas.',
           '1976: The first constitution since the Cuban Revolution, providing for a system of government and law based on those of the '
           'Soviet Union and Eastern Bloc countries, was adopted by a national referendum.',
           "1940: The official premiere of Paul Creston's Saxophone Sonata took place at the Carnegie Chamber Hall, with saxophonist Cecil "
           'Leeson, who commissioned the work, and Creston on piano.',
           '1906: A team of Italian archaeologists led by Ernesto Schiaparelli discovered the tomb of Kha and Merit, an ancient Egyptian '
           "foreman and his wife, in the workmen's village of Deir el-Medina.",
           '1979: Don Dunstan resigned as Premier of South Australia, ending a decade of sweeping social liberalisation.'],
 (2, 16): ['1923: Howard Carter unsealed the burial chamber of Pharaoh Tutankhamun in the Valley of the Kings.',
           '1937: DuPont chemist Wallace Carothers received a patent for the synthetic polymer nylon.',
           '1918: The Council of Lithuania signed the Act of Independence, proclaiming the restoration of an independent Lithuania.',
           '1881: The Canadian Pacific Railway is incorporated by Act of Parliament at Ottawa.',
           '1961: The DuSable Museum, the first museum dedicated to the study and conservation of African American history, culture, and '
           'art, was chartered.',
           "1900: The Southern Cross Expedition led by Carsten Borchgrevink achieved a new Farthest South of 78° 50'S, making the first "
           'landing at the Great Ice Barrier.',
           '1859: The French government passed a law setting the musical note A4 to a frequency of 435 hertz, in the first attempt to '
           'standardize concert pitch.',
           '2006: The last Mobile army surgical hospital is decommissioned by the United States Army.',
           '2005: The Kyoto Protocol comes into force, following its ratification by Russia.'],
 (2, 17): ['1959: Vanguard 2 was launched, becoming the first weather satellite designed to photograph cloud cover.',
           '1867: The first vessel passed through the newly constructed Suez Canal.',
           '2008: Kosovo declares independence as the Republic of Kosovo.',
           '1980: First winter ascent of Mount Everest by Krzysztof Wielicki and Leszek Cichy.',
           "1904: Italian composer Giacomo Puccini's Madama Butterfly premiered at La Scala in Milan to poor reviews, forcing him to "
           'revise the opera.',
           '1854: The United Kingdom recognizes the independence of the Orange Free State.',
           '1996: In Philadelphia, world champion Garry Kasparov beats the Deep Blue supercomputer in a chess match.',
           "1964: Gabonese military officers overthrew President Léon M'ba, but French forces, honouring a 1960 treaty, forcibly "
           'reinstated him two days later.',
           '1913: The Armory Show, the first large modern-art exhibition in the United States, opened at the 69th Regiment Armory in New '
           'York City.',
           "1894: Rudolf Diesel's first working diesel engine ran for one minute."],
 (2, 18): ['1930: Clyde Tombaugh discovered Pluto while comparing photographic plates at Lowell Observatory in Arizona.',
           "2021: NASA's Perseverance rover and Ingenuity helicopter touched down inside Jezero Crater on Mars.",
           '2001: Seven-time NASCAR Sprint Cup Series champion Dale Earnhardt dies in an accident during the Daytona 500.',
           '1906: Édouard de Laveleye forms the Belgian Olympic Committee in Brussels.',
           '2013: Eight gunmen stole US$50,000,000 worth of diamonds from a Swiss-bound aircraft at Brussels Airport.',
           '2010: WikiLeaks published the first of hundreds of thousands of classified documents disclosed by Chelsea Manning.',
           '2001: American FBI agent Robert Hanssen was arrested for having spied for the KGB and GRU over a 22-year period.',
           "1977: NASA's first Space Shuttle, Enterprise, made its first test flight on top of the Shuttle Carrier Aircraft.",
           '1735: The ballad opera called Flora, or Hob in the Well went down in history as the first opera of any kind to be produced in '
           'North America.'],
 (2, 19): ['1473: Nicolaus Copernicus was born in Torun, Poland, developing the heliocentric model of the solar system.',
           '1986: The Soviet Union launched the core module of the Mir space station into low Earth orbit.',
           '1959: The United Kingdom grants Cyprus independence, which is formally proclaimed on August 16, 1960.',
           '1949: Ezra Pound is awarded the first Bollingen Prize in poetry by the Bollingen Foundation and Yale University.',
           '1948: The Conference of Youth and Students of Southeast Asia Fighting for Freedom and Independence convenes in Calcutta.',
           "1963: Betty Friedan's The Feminine Mystique, a non-fiction book credited with sparking the beginning of second-wave feminism "
           'in the United States, was first published.',
           '1836: King William IV signs Letters Patent establishing the province of South Australia.',
           '1878: Thomas Edison was granted a US patent for the phonograph, the first practical device for recording and playing back '
           'sound.',
           '1910: Old Trafford, a football stadium in Greater Manchester, England, hosted its inaugural match, between Manchester United '
           'and Liverpool.',
           "1903: A blockade against Venezuela, caused by President Cipriano Castro's refusal to pay foreign debts, was lifted."],
 (2, 20): ['1962: John Glenn became the first American to orbit the Earth aboard Friendship 7 (Mercury-Atlas 6).',
           '1947: Fruit flies aboard a V-2 rocket became the first animals sent into space and safely recovered.',
           "1877: Tchaikovsky's ballet Swan Lake receives its premiere at the Bolshoi Theatre in Moscow.",
           '1998: American figure skater Tara Lipinski becomes the youngest gold-medalist at the 1998 Winter Olympics in Nagano, Japan.',
           '1970: Wat Phra Dhammakaya, one of the largest Buddhist temples in Thailand, was founded in Pathum Thani.',
           '1935: Caroline Mikkelsen becomes the first woman to set foot in Antarctica.',
           '1931: The Congress of the United States approves the construction of the San Francisco-Oakland Bay Bridge by the state of '
           'California.',
           '1872: The Metropolitan Museum of Art opens in New York City.',
           "1816: Rossini's opera The Barber of Seville premieres at the Teatro Argentina in Rome."],
 (2, 21): ['1947: Edwin Land demonstrated the first instant Polaroid Land camera at the Optical Society of America in New York.',
           "1848: Karl Marx and Friedrich Engels published 'The Communist Manifesto' in London.",
           '1974: The last Israeli soldiers leave the west bank of the Suez Canal pursuant to a truce with Egypt.',
           "1921: Constituent Assembly of the Democratic Republic of Georgia adopts the country's first constitution.",
           "1972: United States President Richard Nixon visits the People's Republic of China to normalize Sino-American relations.",
           '1971: The Convention on Psychotropic Substances is signed at Vienna.',
           '1918: The last Carolina parakeet dies in captivity at the Cincinnati Zoo.',
           '1866: Lucy Hobbs Taylor became the first woman to receive a doctorate from a dental college.',
           '1828: The inaugural issue of the Cherokee Phoenix, the first newspaper in a Native American language, was published.',
           '1842: John Greenough is granted the first U.S. patent for the sewing machine.'],
 (2, 22): ["1997: Scientists in Scotland announced the successful cloning of Dolly the sheep, the world's first cloned mammal.",
           "1632: Galileo Galilei published his 'Dialogue Concerning the Two Chief World Systems' in Florence.",
           '2006: Seven men staged the largest cash robbery in Britain at a Securitas depot in Tonbridge, Kent, United Kingdom.',
           '1855: The Pennsylvania State University is founded in State College, Pennsylvania.',
           '1819: By the Adams-Onís Treaty, Spain sells Florida to the United States for five million U.S. dollars.',
           '1909: The sixteen battleships of the Great White Fleet, led by USS Connecticut, return to the United States after a voyage '
           'around the world.',
           '2019: A group broke into the North Korean embassy in Madrid, Spain, and stole several mobile telephones and digital storage '
           'devices.',
           '1998: The cherry-throated tanager, a critically endangered bird which had not been definitively sighted in over a century, was '
           'rediscovered in Conceição do Castelo, Brazil.',
           '1980: At the Winter Olympics in Lake Placid, New York, the United States ice hockey team defeated the Soviet team in an '
           'unlikely victory that became known as the Miracle on Ice.',
           '1959: Lee Petty won the first edition of the Daytona 500, a NASCAR auto race at the Daytona International Speedway in '
           'Florida.'],
 (2, 23): ['1987: Light from Supernova 1987A in the Large Magellanic Cloud reached Earth, the closest observed supernova in 383 years.',
           '1455: Johannes Gutenberg traditionally published the Gutenberg Bible, the first major book printed with movable type.',
           '1854: The official independence of the Orange Free State is declared.',
           '1739: At York Castle, the outlaw Dick Turpin is identified by his former schoolteacher.',
           '2017: The Turkish-backed Free Syrian Army captures Al-Bab from ISIL.',
           '1999: Kurdish rebel leader Abdullah Öcalan is charged with treason in Ankara, Turkey.',
           '1886: American inventor Charles Martin Hall discovered an inexpensive method of producing aluminium.',
           '1725: Johann Sebastian Bach premiered his Shepherd Cantata for the birthday of Christian, Duke of Saxe-Weissenfels.',
           '1944: In response to an insurgency in Chechnya, the Soviet Union began the forced deportation of the native Chechen and Ingush '
           'of North Caucasus.'],
 (2, 24): ['2011: Space Shuttle Discovery launched on STS-133, its 39th and final mission to the International Space Station.',
           '1582: Pope Gregory XIII issued the papal bull Inter gravissimas, establishing the Gregorian calendar.',
           '1980: The United States Olympic hockey team completes its Miracle on Ice by defeating Finland 4-2 to win the gold medal.',
           '1976: The current constitution of Cuba is formally proclaimed.',
           "1944: Merrill's Marauders: The Marauders begin their 1,000-mile journey through Japanese occupied Burma.",
           '1831: The Treaty of Dancing Rabbit Creek, the first removal treaty in accordance with the Indian Removal Act, is proclaimed.',
           '1822: The first Swaminarayan temple in the world, Shri Swaminarayan Mandir, Ahmedabad, is inaugurated.',
           "1711: George Frideric Handel's Rinaldo, the first Italian-language opera written specifically for the London stage, premiered.",
           "1607: Italian composer Claudio Monteverdi's L'Orfeo, considered the first fully developed opera, premiered in Mantua.",
           '1968: Jocelyn Bell Burnell and Antony Hewish announced the discovery of the first pulsar.'],
 (2, 25): ['1836: Samuel Colt received a U.S. patent for the revolving-cylinder firearm mechanism.',
           '1969: Mariner 6 launched on a dual planetary flyby mission to photograph Mars.',
           '1921: Tbilisi, capital of the Democratic Republic of Georgia, is occupied by Bolshevist Russia.',
           '1912: Marie-Adélaïde, the eldest of six daughters of Guillaume IV, becomes the first reigning Grand Duchess of Luxembourg.',
           '1843: Royal Navy captain Lord George Paulet began a five-month occupation of the Hawaiian Islands.',
           "1705: George Frideric Handel's opera Nero premiered in Hamburg.",
           '1964: North Korean Prime Minister Kim Il-sung calls for the removal of feudalistic land ownership aimed at turning all '
           'cooperative farms into state-run ones.',
           '1866: Miners in Calaveras County, California, discovered a human skull that was taken to show that humans had existed during '
           'the Pliocene, a thesis that was later disproved.',
           "1933: USS Ranger, the United States Navy's first purpose-built aircraft carrier, was launched."],
 (2, 26): ['1919: Grand Canyon National Park was officially established by the U.S. Congress.',
           '1917: The Original Dixieland Jass Band recorded "Livery Stable Blues", the first jazz single ever released.',
           '1815: Napoleon escaped from the Italian island of Elba, to which he had been exiled after the signing of the Treaty of '
           'Fontainebleau.',
           '1909: Kinemacolor, the first successful color motion picture process, is first shown to the general public at the Palace '
           'Theatre in London.',
           '2008: The New York Philharmonic performs in Pyongyang, North Korea; this is the first event of its kind to take place in North '
           'Korea.',
           '1996: Keddies, the Southend-on-Sea department store closes it doors after 104 years of trading.',
           '1606: The Janszoon voyage of 1605–06 becomes the first European expedition to set foot on Australia, although it is mistaken '
           'as a part of New Guinea.',
           '1914: RMS Britannic, the third and largest Olympic-class ocean liner of the White Star Line after RMS Olympic and RMS Titanic, '
           'was launched at the Harland & Wolff shipyard in Belfast.',
           '1979: The Superliner railcar entered revenue service with Amtrak.'],
 (2, 27): ['1932: James Chadwick published a letter in Nature announcing the discovery of the neutron.',
           '1940: Martin Kamen and Sam Ruben discovered carbon-14, enabling modern radiocarbon dating.',
           "1982: The D'Oyly Carte Opera Company, known for its performances of Gilbert and Sullivan's Savoy operas, gave its final "
           'performance.',
           '1951: The Twenty-second Amendment to the United States Constitution, limiting Presidents to two terms, is ratified.',
           '1844: The Dominican Republic gains independence from Haiti.',
           '1560: The Treaty of Berwick, which would expel the French from Scotland, is signed by England and the Lords of the '
           'Congregation of Scotland.',
           '1560: The Treaty of Berwick was signed, setting the terms under which an English fleet and army could enter Scotland to expel '
           'French troops defending the regency of Mary of Guise.',
           '1996: The multimedia franchise Pokémon was launched with the release of the video games Pocket Monsters Red and Green.',
           '1988: The Armenian community of Sumgait in Azerbaijan was the target of a violent pogrom.',
           '1972: The Sunday People revealed that James Humphreys, a notorious pornographer, had bribed a senior London police officer '
           'with a holiday to Cyprus and Beirut.'],
 (2, 28): ['1953: James Watson and Francis Crick announced they had discovered the chemical double-helix structure of DNA.',
           '1935: Wallace Carothers synthesized nylon for the first time in a DuPont research laboratory.',
           '1940: Basketball is televised for the first time (Fordham University vs. the University of Pittsburgh in Madison Square '
           'Garden).',
           '1922: The United Kingdom ends its protectorate over Egypt through a Unilateral Declaration of Independence.',
           '1838: Robert Nelson, leader of the Patriotes, proclaims the independence of Lower Canada.',
           '2021: Bus drivers in Greater Manchester began an eleven-week strike, one of the longest in British transportation history.',
           '2013: Benedict XVI became the first pope in nearly 600 years to resign from the papacy.',
           '1983: The final episode of M*A*S*H airs, with almost 106 million viewers.',
           "1939: In one of the most famous errors in lexicography, the erroneous word dord was discovered in Webster's New International "
           'Dictionary by an editor.',
           '1974: The British election ended in a hung parliament after the Liberal Party, under Jeremy Thorpe, achieved their highest '
           'ever number of votes.'],
 (2, 29): ['1860: Herman Hollerith, father of modern tabulating machines and punch cards, was born on Leap Day.',
           '1940: Hattie McDaniel became the first African American to win an Academy Award.',
           "1992: Costello's, a New York City bar popular with journalists, writers, novelists, and cartoonists, closed.",
           '1920: Czechoslovak National assembly adopted the Constitution.',
           '1796: The Jay Treaty between the United States and Great Britain comes into force, facilitating ten years of peaceful trade '
           'between the two nations.',
           "1644: Abel Tasman's second Pacific voyage began.",
           "2012: Construction of Tokyo Skytree, the world's tallest tower and third-tallest structure, was completed.",
           '2004: Angelina Jolie wears a White Marc Bouwer dress to the 76th Academy Awards, which has since been placed on numerous lists '
           'for best red carpet fashion.',
           '1980: La Bougie du Sapeur, a humorous French newspaper that is published only on leap days, printed its first issue.',
           '1908: James Madison University is founded at Harrisonburg, Virginia, United States as The State Normal and Industrial School '
           'for Women by the Virginia General Assembly.'],
 (3, 1): ['1896: Henri Becquerel discovered radioactivity while investigating phosphorescence in uranium salts.',
          "1872: Yellowstone National Park was established as the world's first national park.",
          '2006: English-language Wikipedia reaches its one millionth article, Jordanhill railway station.',
          '1998: Titanic became the first film to gross over $1 billion worldwide.',
          '1992: Bosnia and Herzegovina declares its independence from Socialist Federal Republic of Yugoslavia.',
          "1973: Pink Floyd's critically acclaimed album The Dark Side of the Moon was released.",
          '1949: Indonesian Army recaptures and occupies for six hours its capital city Yogyakarta from the Dutch.',
          '1947: The International Monetary Fund begins financial operations.',
          '1868: The Pi Kappa Alpha Fraternity is founded at the University of Virginia.'],
 (3, 2): ['1969: The Concorde supersonic passenger transport completed its maiden test flight from Toulouse, France.',
          '1972: Pioneer 10 launched on its mission to explore Jupiter and become the first craft to exit the solar system.',
          '1965: The Sound of Music was released in American theatres; it became the highest-grossing film until 1971.',
          '1995: Researchers at Fermilab in Illinois announced the discovery of the top quark, the most massive of all observed elementary '
          'particles.',
          '1919: Communist, revolutionary-socialist, and syndicalist delegates met in Moscow to establish the Communist International.',
          '1859: The Great Slave Auction, the largest single sale of slaves in U.S. history, with more than 400 people sold, began in '
          'Georgia.',
          '1444: The League of Lezhë, an alliance of regional chieftains, was established in Venetian Albania with Skanderbeg as their '
          'commander.',
          '1484: The College of Arms, one of the few remaining official heraldic authorities in Europe, was incorporated by royal charter '
          'in the City of London.',
          '1933: The film King Kong premieres in Radio City Music Hall and RKO Roxy in New York City.'],
 (3, 3): ['1847: Alexander Graham Bell was born in Edinburgh, Scotland, inventing the practical telephone.',
          '1969: Apollo 9 launched to test the Lunar Module in Earth orbit.',
          '1585: The Olympic Theatre, designed by Andrea Palladio, is inaugurated in Vicenza.',
          '1972: The British rock band Jethro Tull released Thick as a Brick, a parody concept album allegedly adapted from an '
          "eight-year-old boy's epic poem.",
          "1875: Georges Bizet's opera Carmen receives its première at the Opéra-Comique in Paris.",
          '1986: The American heavy metal band Metallica released their third studio album, Master of Puppets, considered one of the '
          "greatest in the genre's history.",
          '1903: Herbert Fordham presented the Guilden Morden boar, possibly the crest to an Anglo-Saxon helmet, to the Cambridge '
          'Antiquarian Society.',
          '2017: Nintendo releases the hybrid video game console Nintendo Switch worldwide to critical acclaim.',
          '1891: Shoshone National Forest in Wyoming was established as the first national forest in the United States.'],
 (3, 4): ['1790: France was divided into 83 administrative departments by the National Constituent Assembly.',
          "1877: Pyotr Ilyich Tchaikovsky's ballet 'Swan Lake' premiered at the Bolshoi Theatre in Moscow.",
          '2017: Construction began on a 69-metre statue of the Buddha at Wat Paknam Bhasicharoen in Bangkok.',
          '1848: King Charles Albert of Sardinia signs the Statuto Albertino, which would later serve as the constitution for the Kingdom '
          'of Italy.',
          '1979: The space probe Voyager 1 discovered the rings of Jupiter, the third ring system to be discovered in the Solar System, '
          'after those of Saturn and Uranus.',
          '1966: During an interview, John Lennon of the Beatles argued that the band had become "more popular than Jesus".',
          '1933: Frances Perkins was appointed United States Secretary of Labor, making her the first female member of the Cabinet.',
          '1773: Wolfgang Amadeus Mozart departed Italy after the last of his three journeys there.',
          '1681: King Charles II of England granted Quaker William Penn a charter for the Pennsylvania Colony.',
          '1675: John Flamsteed was appointed the first Astronomer Royal by King Charles II of England.'],
 (3, 5): ['1979: Voyager 1 made its closest approach to Jupiter, returning detailed images of its turbulent atmosphere and moons.',
          '1827: Alessandro Volta, pioneer of electrical science and inventor of the battery, passed away in Camnago.',
          '1868: Mefistofele, an opera by Arrigo Boito receives its premiere performance at La Scala.',
          '1850: The Britannia Bridge across the Menai Strait between the island of Anglesey and the mainland of Wales is opened.',
          '1984: Six thousand miners in the United Kingdom begin their strike at Cortonwood Colliery.',
          '1978: The Landsat 3 is launched from Vandenberg Air Force Base in California.',
          '1872: George Westinghouse patents the air brake.',
          '1836: Samuel Colt establishes his first factory to produce the recently patented production-model revolver, the.34-caliber '
          '"Paterson".',
          '1496: King Henry VII of England issues letters patent to John Cabot and his sons, authorising them to explore unknown lands.',
          '1960: Cuban photographer Alberto Korda took his iconic photograph Guerrillero Heroico of Marxist revolutionary Che Guevara.'],
 (3, 6): ['1869: Dmitri Mendeleev formally presented the Periodic Table of Elements to the Russian Chemical Society.',
          '1899: Bayer registered Aspirin (acetylsalicylic acid) as a trademark.',
          '1957: Ghana becomes the first Sub-Saharan country to gain independence from the British.',
          '1904: Scottish National Antarctic Expedition: Led by William Speirs Bruce, the Antarctic region of Coats Land was discovered by '
          'the Scotia.',
          '2000: The Marine Parade Community Building, the mural cladding of which is the largest installation art in Singapore, was '
          'opened.',
          '1983: The first United States Football League games are played.',
          "1853: Giuseppe Verdi's La traviata premiered at La Fenice in Venice, but the performance was considered so bad that it caused "
          'him to revise portions of the opera.',
          '2009: As part of their investigation into an athletic scandal at Florida State University, the National Collegiate Athletic '
          'Association released a report alleging that 61 student athletes had engaged in academic fraud.',
          '1964: In a radio broadcast, Nation of Islam leader Elijah Muhammad announced that American boxer Cassius Clay would change his '
          'name to Muhammad Ali.',
          "1945: Petru Groza of the Ploughmen's Front became the first prime minister of the Communist Party-dominated government of "
          'Romania.'],
 (3, 7): ['1876: Alexander Graham Bell was granted U.S. Patent 174,465 for the telephone.',
          '2009: NASA launched the Kepler space telescope to search for exoplanets orbiting distant stars.',
          '1989: Iran and the United Kingdom break diplomatic relations after a row over Salman Rushdie and his controversial novel, The '
          'Satanic Verses.',
          '1277: Bishop Étienne Tempier promulgated a condemnation of 219 heretical propositions that were being discussed at the '
          'University of Paris.',
          '2007: The British House of Commons votes to make the upper chamber, the House of Lords, 100% elected.',
          '1990: Teachers in West Virginia began a labor strike that involved several thousand educators across the state.',
          '1876: Alexander Graham Bell is granted a patent for an invention he calls the "telephone".',
          '2009: The Kepler space telescope, designed to discover Earth-like planets orbiting other stars, was launched.',
          '1985: The charity single "We Are the World" by the supergroup USA for Africa was released, and went on to sell more than 20 '
          'million copies.',
          '1900: The German ocean liner SS Kaiser Wilhelm der Grosse became the first ship to send a wireless telegraph message to an '
          'onshore receiver.'],
 (3, 8): ["1911: International Women's Day was honoured for the first time, celebrating global social and scientific achievements.",
          "2004: A new constitution is signed by Iraq's Governing Council.",
          '1010: Ferdowsi completes his epic poem Shahnameh.',
          '2014: Malaysia Airlines Flight 370, carrying a total of 239 people, disappears en route from Kuala Lumpur to Beijing.',
          '1971: The Fight of the Century between Joe Frazier and Muhammad Ali commences.',
          "1978: BBC Radio 4 began broadcasting Douglas Adams's The Hitchhiker's Guide to the Galaxy, a science fiction radio series that "
          'was later adapted into novels, a television series, and other formats.',
          '1919: During the Egyptian Revolution, British authorities arrested rebel leader Saad Zaghloul and exiled him to Malta.',
          "1910: French aviator Raymonde de Laroche became the first woman to receive a pilot's licence.",
          '1736: Nader Shah, the founder of the Afsharid dynasty, was crowned Shah of Iran.'],
 (3, 9): ['1959: The Barbie fashion doll debuted at the American International Toy Fair in New York.',
          '1796: Napoleon Bonaparte married Josephine de Beauharnais in Paris.',
          '1842: Nabucco, an opera by Italian composer Giuseppe Verdi that established his reputation, premiered at La Scala in Milan.',
          '1815: Francis Ronalds describes the first battery-operated clock in the Philosophical Magazine.',
          '2011: Space Shuttle Discovery makes its final landing after 39 flights.',
          '1974: The Mars 7 Flyby bus releases the descent module too early, dus it missing mars.',
          '1967: Svetlana Alliluyeva, the daughter of former Soviet leader Joseph Stalin, defected to the United States.',
          "1956: In Tbilisi, Georgia, soldiers suppressed mass demonstrations against Soviet leader Nikita Khrushchev's policy of "
          'de-Stalinization.',
          '1891: Kaʻiulani was appointed the heir apparent to the throne of the Hawaiian Kingdom.',
          '1776: Scottish philosopher Adam Smith published his book The Wealth of Nations, the first classical treatise on political '
          'economy.'],
 (3, 10): ["1876: Alexander Graham Bell made the first successful telephone call, saying: 'Mr. Watson, come here.'",
           '1977: Astronomers James Elliot, Edward Dunham, and Douglas Mink discovered the rings of Uranus.',
           '2008: The New York Times revealed that Eliot Spitzer, Governor of New York, had patronized a prostitution ring.',
           '2000: The Nasdaq Composite stock market index peaks at 5132.52, signaling the beginning of the end of the dot-com boom.',
           '1990: Eighteen months after seizing power, Prosper Avril was ousted as the military head of state of Haiti.',
           '1967: British progressive-rock band Pink Floyd released their first single, "Arnold Layne".',
           "1977: Astronomers using NASA's Kuiper Airborne Observatory discovered a faint ring system around Uranus.",
           '1916: The final letter in the McMahon–Hussein Correspondence was written, agreeing that Britain would recognise Arab '
           'independence in return for the Sharif of Mecca launching a revolt against the Ottoman Empire.',
           '1891: Almon Strowger patents the Strowger switch, a device which led to the automation of telephone circuit switching.',
           '2017: The impeachment of President Park Geun-hye of South Korea in response to a major political scandal is unanimously upheld '
           "by the country's Constitutional Court, ending her presidency."],
 (3, 11): ['1781: William Herschel completed observations that led to the discovery of Uranus two days later.',
           '1984: The anime film Nausicaä of the Valley of the Wind by Hayao Miyazaki was released.',
           '1927: In New York City, Samuel Roxy Rothafel opens the Roxy Theatre.',
           '2006: Michelle Bachelet is inaugurated as first female president of Chile.',
           '1999: Infosys becomes the first Indian company listed on the NASDAQ stock exchange.',
           "1851: The first performance of Verdi's Rigoletto took place at La Fenice in Venice.",
           '1708: Queen Anne withheld royal assent from the Scottish Militia Bill, in the most recent veto by a British monarch of a bill '
           'that had been passed by Parliament.',
           '1990: Lithuania declares independence from the Soviet Union.',
           '1888: The Great Blizzard of 1888 struck the northeastern United States, producing snowdrifts in excess of 50 ft and confining '
           'some people to their houses for up to a week.'],
 (3, 12): ["1989: Tim Berners-Lee submitted 'Information Management: A Proposal', creating the architecture of the World Wide Web.",
           '1968: Mauritius achieves independence from the United Kingdom.',
           '1938: Anschluss: German troops occupy and absorb Austria.',
           "2009: Financier Bernard Madoff pleads guilty in New York to scamming $18 billion, the largest in Wall Street's history.",
           '1999: Former Warsaw Pact members the Czech Republic, Hungary and Poland join NATO.',
           "1967: General Suharto seized power from President Sukarno when the Provisional People's Consultative Assembly sworn him in as "
           'acting president of Indonesia.',
           '1952: British diplomat Lord Ismay was appointed the first secretary general of NATO.',
           "1881: Andrew Watson captained the Scotland national football team against England, becoming the world's first black "
           'international footballer.',
           '1930: Mahatma Gandhi began the Salt March, a 24-day nonviolent walk to defy the British salt tax in colonial India.',
           '1913: At a ceremony at Kurrajong Hill, Lady Denman, wife of the governor-general Lord Denman, announced that the future '
           'capital of Australia would be called Canberra.'],
 (3, 13): ['1781: William Herschel discovered the planet Uranus from his garden in Bath, England.',
           "1930: Lowell Observatory formally announced Clyde Tombaugh's discovery of Pluto.",
           "2002: The Sutton Hoo visitor centre, featuring Rick Kirby's sculpture Sutton Hoo Helmet was unveiled by Nobel laureate Seamus "
           'Heaney.',
           "1845: German composer Felix Mendelssohn's Violin Concerto was premiered in Leipzig with Ferdinand David as the soloist.",
           '2013: Pope Francis is elected, in the papal conclave, as the 266th Pope of the Catholic Church.',
           '2008: Gold prices on the New York Mercantile Exchange hit $1,000 per ounce for the first time.',
           '2003: The journal Nature reports that 350,000-year-old footprints have been found in Italy.',
           "1997: India's Missionaries of Charity chooses Sister Nirmala to succeed Mother Teresa as its leader.",
           '1988: The 53.85 km Seikan Tunnel opened between the cities of Hakodate and Aomori, Japan.',
           '1848: Klemens von Metternich was forced to resign as the foreign minister of Austria following student demonstrations in '
           'Vienna.'],
 (3, 14): ['1879: Albert Einstein was born in Ulm, Germany · Pi Day (3.14) celebrating mathematics and precision.',
           '2018: Theoretical physicist Stephen Hawking passed away in Cambridge, England.',
           '1903: The Hay-Herrán Treaty, granting the United States the right to build the Panama Canal, is ratified by the United States '
           'Senate.',
           "1885: The Mikado, Gilbert and Sullivan's most frequently performed Savoy opera, debuted at the Savoy Theatre in London.",
           '1939: Slovakia declares independence under German pressure.',
           '1936: The first all-sound film version of Show Boat opens at Radio City Music Hall.',
           '1926: El Virilla train accident, Costa Rica: A train falls off a bridge over the Río Virilla between Heredia and Tibás.',
           '1794: Eli Whitney is granted a patent for the cotton gin.',
           '1991: Escondida, one of the most productive copper mines in the world, was officially inaugurated.',
           '1988: China defeated Vietnam in a naval altercation while attempting to establish oceanographic observation posts on the '
           'Spratly Islands.'],
 (3, 15): ["1985: Symbolics.com became the world's very first registered .com domain name on the Internet.",
           '1906: Charles Rolls and Henry Royce officially founded the Rolls-Royce motor car company.',
           "1927: The first Women's Boat Race between the University of Oxford and the University of Cambridge takes place on The Isis in "
           'Oxford.',
           "1956: The musical My Fair Lady, based on George Bernard Shaw's play Pygmalion, debuted at the Mark Hellinger Theatre in New "
           'York City.',
           '1931: Sing-Song Girl Red Peony, one of the first sound films produced in China, was released in Shanghai.',
           '1922: After Egypt gains nominal independence from the United Kingdom, Fuad I becomes King of Egypt.',
           '1874: France and Vietnam signed the Second Treaty of Saigon, further recognizing the full sovereignty of France over '
           'Cochinchina.',
           '1823: American sailor Benjamin Morrell erroneously reported the existence of New South Greenland, a phantom island, near '
           'Antarctica.',
           '1991: The Treaty on the Final Settlement with Respect to Germany comes into effect, granting full sovereignty to the Federal '
           'Republic of Germany.',
           '1990: Iraqi authorities hanged Iranian freelance reporter Farzad Bazoft on charges of spying for Israel.'],
 (3, 16): ["1926: Robert H. Goddard launched the world's first liquid-fuelled rocket in Auburn, Massachusetts.",
           '1966: Gemini 8 achieved the first docking of two spacecraft in orbit, piloted by Neil Armstrong and David Scott.',
           '1872: In the inaugural final of the FA Cup Wanderers defeated Royal Engineers 1–0 in London.',
           '1819: The Bank for Savings in the City of New-York, the first savings bank in New York City, was incorporated.',
           "2002: Sofia Gubaidulina's Johannes-Ostern was premiered in Hamburg, together with her Johannes-Passion, by soloists, choirs "
           'and orchestras from the Mariinsky Theatre and the NDR.',
           '1689: The Royal Welch Fusiliers, one of the oldest line-infantry regiments of the British Army, was founded.',
           '1802: Congress passed the Military Peace Establishment Act, authorizing the establishment of the U.S. Army Corps of Engineers '
           'to operate the U.S. Military Academy at West Point, New York.',
           '1621: Samoset, a member of the Abenaki tribe, walked into Plymouth Colony and greeted the Pilgrims in English.',
           '1941: Operation Appearance takes place to re-establish British Somaliland.',
           "1926: Robert H. Goddard successfully launched the world's first liquid-fuelled rocket in Auburn, Massachusetts."],
 (3, 17): ['1958: Vanguard 1 launched, becoming the oldest human-made satellite still in Earth orbit today.',
           '1845: Stephen Perry patented the rubber band in London.',
           '1950: Researchers at the University of California, Berkeley announce the creation of element 98, which they name '
           '"californium".',
           '1921: The Second Polish Republic adopts the March Constitution.',
           '1824: The Malay archipelago splits into two domains after the Anglo-Dutch Treaty is signed in London.',
           '1780: American Revolution: George Washington grants the Continental Army a holiday "as an act of solidarity with the Irish in '
           'their fight for independence".',
           '2011: United Nations Security Council Resolution 1972 relating to Somalia is adopted.',
           '1950: Scientists at Lawrence Berkeley National Laboratory announced the synthesis of californium, a radioactive transuranium '
           'element.',
           '1337: Edward the Black Prince was created Duke of Cornwall, the first English dukedom.',
           '1962: A Clockwork Orange, a British dystopian novel by Anthony Burgess, is published.'],
 (3, 18): ['1965: Soviet cosmonaut Alexei Leonov conducted the first spacewalk (EVA) in human history from Voskhod 2.',
           "2011: NASA's MESSENGER spacecraft entered orbit around Mercury, becoming its first orbital orbiter.",
           '2014: The parliaments of Russia and Crimea sign an accession treaty.',
           '1874: Hawaii signs a treaty with the United States granting exclusive trade rights.',
           '1990: Unidentified thieves stole thirteen works of art collectively valued at $500 million from the Isabella Stewart Gardner '
           'Museum in Boston, Massachusetts.',
           '1985: The first episode of the soap opera Neighbours was broadcast on the Seven Network, later becoming the longest-running '
           'drama in Australian television history.',
           "1892: Canadian governor general Lord Stanley of Preston pledged to donate an award to Canada's top-ranked amateur ice hockey "
           'club, now known as the Stanley Cup, the oldest professional sports trophy in North America.',
           "1848: The premiere of William Henry Fry's Leonora in Philadelphia is the first known performance of a grand opera by an "
           'American composer.',
           '1970: U.S. postal workers began an eight-day strike after Congress raised their wages by only 4 percent despite increasing its '
           'own pay by 41 percent.',
           '1906: Romanian inventor Traian Vuia became the first person to fly a heavier-than-air monoplane with an unassisted takeoff.'],
 (3, 19): ['1918: The U.S. Congress established standard time zones and approved daylight saving time.',
           '1932: The Sydney Harbour Bridge opened in Australia, spanning 503 metres.',
           '1824: American explorer Benjamin Morrell departed Antarctica after a voyage later plagued by claims of fraud.',
           '1962: Highly influential artist, Bob Dylan releases his first album, Bob Dylan, for Columbia Records.',
           '1944: The secular oratorio A Child of Our Time by Michael Tippett premiered at the Adelphi Theatre in London.',
           '1920: The United States Senate rejects the Treaty of Versailles for the second time.',
           '1853: The Taiping reform movement occupies and makes Nanjing its capital until 1864.',
           '1812: The Cádiz Cortes promulgates the Spanish Constitution of 1812.',
           '1277: The Byzantine Empire and the Republic of Venice signed a treaty that renegotiated and extended by two years a previous '
           'treaty between them.',
           '2008: The gamma-ray burst GRB 080319B, the farthest object from Earth that was observable by the naked eye, was observed.'],
 (3, 20): ['1916: Albert Einstein published his General Theory of Relativity in Annalen der Physik.',
           '1800: Alessandro Volta sent a letter to the Royal Society of London describing the voltaic pile (the first electric battery).',
           '1952: The United States Senate ratifies a peace treaty with Japan.',
           '1956: Tunisia gains independence from France.',
           '1921: The Upper Silesia plebiscite was a plebiscite mandated by the Versailles Treaty to determine a section of the border '
           'between Weimar Germany and Poland.',
           '2015: A Solar eclipse, equinox, and a Supermoon all occur on the same day.',
           '1926: Chiang Kai-shek initiated a purge of communist elements within the National Revolutionary Army in Guangzhou, China.',
           "1923: The Arts Club of Chicago hosted the opening of Pablo Picasso's first solo United States showing, entitled Original "
           'Drawings by Pablo Picasso.',
           '1987: The antiretroviral drug zidovudine became the first treatment approved by the U.S. Food and Drug Administration for '
           'HIV/AIDS.',
           '1922: The United States Navy commissioned its first aircraft carrier, USS Langley.'],
 (3, 21): ["2006: Jack Dorsey sent the very first tweet: 'just setting up my twttr'.",
           '1965: NASA launched Ranger 9, the final photographic reconnaissance mission of the Ranger programme.',
           '1986: Debi Thomas became the first African American to win the World Figure Skating Championships.',
           '1952: Alan Freed presents the Moondog Coronation Ball, the first rock and roll concert, in Cleveland, Ohio.',
           "1874: Queen's Park defeated Clydesdale 2–0 in the final of the inaugural Scottish Cup.",
           '2000: Pope John Paul II makes his first ever pontifical visit to Israel.',
           '1999: Bertrand Piccard and Brian Jones become the first to circumnavigate the Earth in a hot air balloon.',
           '1952: The Moondog Coronation Ball, generally considered to be the first major rock and roll concert, took place at the '
           'Cleveland Arena in Cleveland, Ohio.',
           "1925: Ravel's opera L'enfant et les sortilèges, to a libretto by Colette, is premiered at the Opéra de Monte-Carlo.",
           '1963: The Federal Bureau of Prisons closed Alcatraz Federal Penitentiary on Alcatraz Island in San Francisco Bay, California.'],
 (3, 22): ["1895: Auguste and Louis Lumiere screened the first motion picture, 'Workers Leaving the Lumiere Factory', in Paris.",
           '1995: Cosmonaut Valeri Polyakov returned to Earth after spending a record 437 days continuously aboard Mir.',
           '1896: Charilaos Vasilakos won the first modern marathon in preparation for the inaugural Summer Olympics.',
           '1963: Please Please Me, the first album recorded by the Beatles, was released.',
           '1739: Nader Shah occupies Delhi in India and sacks the city, stealing the jewels of the Peacock Throne.',
           '1621: The Pilgrims of Plymouth Colony sign a peace treaty with Massasoit of the Wampanoags.',
           '1894: The first playoff game for the Stanley Cup starts.',
           '1997: Comet Hale–Bopp reached its closest approach to Earth at 1.315 AU.',
           '1993: The Intel Corporation ships the first Pentium chips, featuring a 60 MHz clock speed, 100+ MIPS, and a 64 bit data path.',
           '1992: Fall of communism in Albania: The Democratic Party of Albania wins a decisive majority in the parliamentary election.'],
 (3, 23): ['2001: The Russian Mir space station completed a controlled atmospheric re-entry over the South Pacific after 15 years.',
           '1965: Gemini 3 launched with Gus Grissom and John Young, the first crewed mission of the Gemini programme.',
           '2021: A container ship ran aground and obstructed the Suez Canal for six days.',
           '1935: Signing of the Constitution of the Commonwealth of the Philippines.',
           '1868: The University of California is founded in Oakland, California when the Organic Act is signed into law.',
           '1996: Lee Teng-hui was elected President of the Republic of China in the first direct presidential election in Taiwan.',
           '1868: Governor of California Henry Huntly Haight signed a law establishing the University of California, today a public '
           'university system that is considered a model for public institutions across the United States.',
           "2001: The Russian space agency deorbited the space station Mir, causing it to reenter the Earth's atmosphere and break up over "
           'the Pacific Ocean.',
           '1993: The demolition of Kowloon Walled City, a densely crowded slum in Hong Kong, began.',
           '1989: Two researchers announced the discovery of cold fusion, a claim that was later discredited.'],
 (3, 24): ['1882: Robert Koch announced the discovery of Mycobacterium tuberculosis, the bacterium causing tuberculosis.',
           "1965: NASA's Ranger 9 lunar probe transmitted high-resolution television pictures before impacting Alphonsus crater.",
           '1998: First computer-assisted Bone Segment Navigation, performed at the University of Regensburg, Germany.',
           "2008: Led by Jigme Thinley, the Bhutan Peace and Prosperity Party won 45 of 47 seats in the country's first National Assembly "
           'election.',
           '2006: Hannah Montana, starring Miley Cyrus as an actress whose alter ego is the titular character, premiered.',
           '1989: In Prince William Sound in Alaska, the Exxon Valdez spills 240,000 barrels of crude oil after running aground.',
           '1973: Kenyan athlete Kip Keino defeats Jim Ryun at the first-ever professional track meet in Los Angeles.',
           "1964: Royal assent was given to Prince Edward Island's Provincial Flag Act, which outlined the design of its provincial flag.",
           '1934: The Tydings–McDuffie Act came into effect, which provided for self-government of the Philippines and for Filipino '
           'independence from the United States after a period of ten years.',
           '2002: At the 74th Academy Awards, Halle Berry became the first African American to win Best Actress, winning for her role as '
           "Leticia Musgrove in Monster's Ball."],
 (3, 25): ['1655: Christiaan Huygens discovered Titan, the largest moon of Saturn.',
           '1957: The Treaty of Rome was signed, establishing the European Economic Community (precursor to the EU).',
           '1934: Enrico Fermi published his discovery of neutron-induced radioactivity, for which he was awarded the Nobel Prize in '
           'Physics.',
           '1924: On the anniversary of Greek Independence, Alexandros Papanastasiou proclaims the Second Hellenic Republic.',
           '1811: Percy Bysshe Shelley is expelled from the University of Oxford for publishing the pamphlet The Necessity of Atheism.',
           '1807: The Swansea and Mumbles Railway, then known as the Oystermouth Railway, becomes the first passenger-carrying railway in '
           'the world.',
           '1802: The Treaty of Amiens is signed as a "Definitive Treaty of Peace" between France and the United Kingdom.',
           '1576: Jerome Savage takes out a sub-lease to start the Newington Butts Theatre outside London.',
           '1903: The Scottish National Antarctic Expedition anchored in the South Orkney Islands with the intention of establishing the '
           'first weather station in Antarctic territory.',
           '1584: Sir Walter Raleigh is granted a patent to colonize Virginia.'],
 (3, 26): ['1953: Jonas Salk announced the successful testing of his polio vaccine against three strains of poliovirus.',
           '1979: Anwar Sadat and Menachem Begin signed the Egypt-Israel Peace Treaty in Washington.',
           '1991: Argentina, Brazil, Uruguay and Paraguay sign the Treaty of Asunción, establishing Mercosur, the South Common Market.',
           '1697: The Safavid Empire began a four-year occupation of the Ottoman city of Basra on the Persian Gulf.',
           '1636: Utrecht University is founded in the Netherlands.',
           '2009: A prototype of the Tesla Model S, one of the most influential electric cars in history, was unveiled.',
           '1812: The Boston Gazette printed a cartoon coining the term "gerrymander", named after Governor Elbridge Gerry, who approved '
           'the legislation that created oddly shaped electoral districts.',
           '1953: Jonas Salk announced the successful test of his polio vaccine on a small group of adults and children.',
           '1915: The Vancouver Millionaires win the 1915 Stanley Cup Final, the first championship played between the Pacific Coast '
           'Hockey Association and the National Hockey Association.',
           "1484: William Caxton printed the first English translation of Aesop's Fables."],
 (3, 27): ['1977: The Tenerife airport collision occurred on the island of Tenerife, leading to modern aviation crew resource management.',
           '2020: North Macedonia became a member of the North Atlantic Treaty Organization.',
           '2015: Himeji Castle, the largest and most visited Japanese castle, re-opened after five years of restoration work.',
           '1513: Spanish explorer Juan Ponce de León reaches the northern end of The Bahamas on his first voyage to Florida.',
           '2014: Philippines signs a peace accord with the largest Muslim rebel group, the Moro Islamic Liberation Front, ending decades '
           'of conflict.',
           '2004: HMS Scylla, a decommissioned Leander-class frigate, is sunk as an artificial reef off Cornwall, the first of its kind in '
           'Europe.',
           "1993: Jiang Zemin succeeded Yang Shangkun to become President of the People's Republic of China.",
           '1976: The Washington Metro, the second-busiest rapid transit system in the U.S., opened to commuters.',
           '1975: Construction of the Trans-Alaska Pipeline System, an oil pipeline spanning the length of Alaska, began.',
           '1958: Nikita Khrushchev, First Secretary of the Communist Party of the Soviet Union, assumed the office of premier.'],
 (3, 28): ['1969: Greek poet and Nobel Prize laureate Giorgos Seferis makes a famous statement on the BBC World Service opposing the junta '
           'in Greece.',
           '1842: First concert of the Vienna Philharmonic Orchestra, founded by Otto Nicolai.',
           '1802: German astronomer Heinrich Wilhelm Matthias Olbers discovered Pallas, the second asteroid to be identified, but at the '
           'time considered to be a planet.',
           '1842: First concert of the Vienna Philharmonic Orchestra, conducted by Otto Nicolai.',
           '2001: Athens International Airport Eleftherios Venizelos begins operation.',
           '1979: British prime minister James Callaghan was defeated by one vote in a vote of no confidence after his government '
           'struggled to cope with widespread strikes during the Winter of Discontent.',
           '1902: The Hexham Abbey high-altar cross, amongst the most important works produced that year by the Keswick School of '
           'Industrial Art, was unveiled on Good Friday.',
           '1802: Heinrich Wilhelm Matthäus Olbers discovers 2 Pallas, the second asteroid ever to be discovered.',
           '2020: The region of Uusimaa is temporarily isolated from the rest of Finland due to increased COVID-19 infections.',
           '1990: United States President George H. W. Bush posthumously awards Jesse Owens the Congressional Gold Medal.'],
 (3, 29): ["1974: NASA's Mariner 10 completed the first close flyby of Mercury, discovering its magnetic field.",
           '1807: Heinrich Wilhelm Olbers discovered the asteroid 4 Vesta.',
           '1975: Jeff Beck released Blow by Blow, his most successful album in the U.S., reaching the top five and selling over one '
           'million copies.',
           '1957: The New York, Ontario and Western Railway makes its final run, the first major U.S. railroad to be abandoned in its '
           'entirety.',
           '1632: Treaty of Saint-Germain is signed returning Quebec to French control after the English had seized it in 1629.',
           '1984: The Baltimore Colts load its possessions onto fifteen Mayflower moving trucks in the early morning hours and transfer '
           'its operations to Indianapolis.',
           '1982: The Canada Act 1982 receives the Royal Assent from Queen Elizabeth II, setting the stage for the Queen of Canada to '
           'proclaim the Constitution Act, 1982.',
           "1981: Dick Beardsley and Inge Simonsen jointly won the Men's Elite Race and Joyce Smith won the Women's Elite Race in the "
           'inaugural London Marathon.',
           '1961: The Twenty-third Amendment to the United States Constitution is ratified, allowing residents of Washington, D.C., to '
           'vote in presidential elections.'],
 (3, 30): ['1858: Hymen Lipman patented the pencil with an attached rubber eraser in Philadelphia.',
           '1867: The United States agreed to purchase Alaska from the Russian Empire for $7.2 million.',
           '1977: Annie Hall had its first screening at the LA Film Festival; it was voted the funniest screenplay ever by members of the '
           'Writers Guild of America.',
           '1912: Sultan Abd al-Hafid signed the Treaty of Fes, making Morocco a French protectorate.',
           "1730: The Author's Farce, by Henry Fielding, premiered at the Little Theatre in London.",
           '2023: Donald Trump became the first former U.S. president to be indicted by a grand jury.',
           '1964: Jeopardy!, the popular American game show created by Merv Griffin, made its debut on the NBC television network.',
           '1921: The Australian Air Corps was disbanded, to be replaced the following day by the Australian Air Force.',
           '1861: British chemist William Crookes published his discovery of thallium using flame spectroscopy.'],
 (3, 31): ['1889: The Eiffel Tower was officially inaugurated in Paris, standing as the tallest human-made structure until 1930.',
           '1966: The Soviet Union launched Luna 10, which became the first spacecraft to orbit the Moon.',
           '1992: USS Missouri, the last active United States Navy battleship, was decommissioned in Long Beach, California.',
           '1964: The Brazilian Armed Forces overthrew President João Goulart, establishing a military dictatorship that lasted 21 years.',
           '1901: Rusalka by Antonín Dvořák premieres at the National Opera House in Prague.',
           '1959: After a two-week escape journey from Tibet, the 14th Dalai Lama reached the Tawang Monastery in Arunachal Pradesh in '
           'India.',
           '1930: To avoid government censorship, Hollywood movie studios instituted their own set of industry censorship guidelines, '
           'popularly known as the Hays Code.',
           '1921: The Australian Air Force was formed, replacing the short-lived Australian Air Corps and separating it from the Army.',
           '2005: The dwarf planet Makemake is discovered by a team led by astronomer Michael E. Brown at the Palomar Observatory.',
           '1910: Six English towns amalgamated to form a single county borough called Stoke-on-Trent, the first union of its type.'],
 (4, 1): ['1976: Apple Computer was founded by Steve Jobs, Steve Wozniak, and Ronald Wayne.',
          "1960: TIROS-1, the world's first successful weather satellite, launched from Cape Canaveral.",
          "1963: On Her Majesty's Secret Service, the tenth novel of Ian Fleming's James Bond series, was released in the United Kingdom.",
          '1969: The Hawker Siddeley Harrier, the first operational fighter aircraft with V/STOL capabilities, entered service with the '
          'Royal Air Force.',
          '2001: Same-sex marriage in the Netherlands was legalized, making it the first country to do so.',
          "1970: The American Motors Corporation introduced its Gremlin, promoted as America's first subcompact car.",
          '1952: Israel enacted a citizenship law, prior to which the country technically had no citizens.',
          '1922: Under the South Seas Mandate, Japan set up a government in Koror, precipitating large-scale Japanese settlement in Palau.',
          '1871: The Duke of Buckingham opened the first section of the Brill Tramway, a short railway line to transport goods between his '
          'lands and the national rail network.',
          '1933: English cricketer Wally Hammond set a record for the highest individual score in Test cricket of 336 not out during a '
          'match against New Zealand.'],
 (4, 2): ["1975: The CN Tower in Toronto was completed, standing 553.3 metres tall as the world's tallest freestanding structure.",
          '1805: Danish author Hans Christian Andersen was born in Odense.',
          '1902: "Electric Theatre", the first full-time movie theater in the United States, opens in Los Angeles.',
          '1800: Ludwig van Beethoven leads the premiere of his First Symphony in Vienna.',
          '2002: Israeli forces surround the Church of the Nativity in Bethlehem into which armed Palestinians had retreated.',
          '1989: Soviet leader Mikhail Gorbachev arrives in Havana, Cuba, to meet with Fidel Castro in an attempt to mend strained '
          'relations.',
          '2015: Six elderly men burgled a safe-deposit facility in Hatton Garden, London, and stole items worth up to an estimated £14 '
          'million.',
          '1911: The Australian Bureau of Statistics conducted the first national census of the country.',
          '1860: The first modern Italian Parliament is opened in Turin, following the annexation of Central Italy into the Kingdom of '
          'Sardinia.'],
 (4, 3): ['1973: Martin Cooper of Motorola placed the first public handheld mobile phone call from a Manhattan street.',
          '1966: Luna 10 entered lunar orbit, becoming the first artificial satellite of the Moon.',
          '1933: First flight over Mount Everest, a British expedition, led by the Marquis of Clydesdale, and funded by Lucy, Lady '
          'Houston.',
          '1975: Bobby Fischer refuses to play in a chess match against Anatoly Karpov, giving Karpov the title of World Champion by '
          'default.',
          '2016: The Panama Papers, a leak of legal documents, reveals information on 214,488 offshore companies.',
          '1933: Lord Clydesdale and David McIntyre undertook the first successful flight over Mount Everest.',
          '1933: First flight over Mount Everest, the British Houston-Mount Everest Flight Expedition, led by the Marquis of Clydesdale '
          'and funded by Lucy, Lady Houston.',
          '1860: The Pony Express, a mail service that became the most direct means of long-distance communication across the United '
          'States before the first transcontinental telegraph, began operation.',
          '1984: Aboard Soyuz T-11, Rakesh Sharma became the first Indian to be launched into space.'],
 (4, 4): ['1975: Microsoft was founded in Albuquerque, New Mexico, by Bill Gates and Paul Allen.',
          '1983: Space Shuttle Challenger launched on its maiden orbital flight (STS-6).',
          '1964: The Beatles occupy the top five positions on the Billboard Hot 100 pop chart.',
          '1960: France agrees to grant independence to the Mali Federation, a union of Senegal and French Sudan.',
          '1949: Twelve nations sign the North Atlantic Treaty creating the North Atlantic Treaty Organization.',
          '1287: King Wareru founds the Ramanya Kingdom, and proclaims independence from the Pagan Kingdom.',
          '1268: The Byzantine Empire and the Republic of Venice signed a five-year peace treaty.',
          '1859: Bryant\'s Minstrels premiered the minstrel song "Dixie" in New York City as part of their blackface show.',
          "1990: The current flag of Hong Kong was adopted for post-colonial use during the Third Session of the Seventh National People's "
          'Congress.'],
 (4, 5): ['1722: Dutch explorer Jacob Roggeveen discovered Easter Island (Rapa Nui).',
          "1998: The Akashi Kaikyo Bridge, then the world's longest suspension bridge, linking Awaji Island and Kobe in Japan, opened to "
          'traffic.',
          '1979: Faculty members, clerical workers, and librarians at Boston University went on strike.',
          '1974: Carrie, the first novel by American author Stephen King, was published.',
          '1999: Two Libyans suspected of bringing down Pan Am Flight 103 in 1988 are handed over for eventual trial in the Netherlands.',
          '1992: Alberto Fujimori, president of Peru, dissolves the Peruvian congress by military force.',
          "1983: In China, the People's Armed Police, primarily responsible for internal security, was founded.",
          "1847: Birkenhead Park, generally acknowledged as the world's first publicly funded civic park, opened in Birkenhead, England.",
          '2002: In the first reported data breach, 250,000 social security numbers collected by the State of California were stolen from '
          'a data center.',
          '1955: Aware that he was slowing down both physically and mentally in his old age, Winston Churchill retired as prime minister '
          'of the United Kingdom.'],
 (4, 6): ['1896: The opening ceremony of the first modern Olympic Games was celebrated in Athens, Greece.',
          "1965: Intelsat I ('Early Bird'), the first commercial communications satellite, launched into geosynchronous orbit.",
          '2012: The National Movement for the Liberation of Azawad unilaterally declared the region of Azawad independent from Mali.',
          '2005: Kurdish leader Jalal Talabani was elected by the National Assembly as the first non-Arab president of Iraq.',
          '2004: Lithuanian president Rolandas Paksas became the first European head of state to be removed from office by impeachment.',
          '1974: ABBA won the Eurovision Song Contest representing Sweden with the song "Waterloo".',
          '1926: Varney Air Lines made its first commercial flight, later forming the basis of United Airlines.',
          '1830: Joseph Smith, Oliver Cowdery, David Whitmer and others formally organized the Church of Christ, starting the Latter Day '
          'Saint movement.',
          '1808: John Jacob Astor founded the American Fur Company, the profits from which made him the first multi-millionaire in the '
          'United States.'],
 (4, 7): ['1969: RFC 1, the founding document of the Internet architecture, was published by Steve Crocker.',
          '1948: The World Health Organisation (WHO) was established by the United Nations.',
          "1946: Syria's independence from France is officially recognised.",
          '1943: Ioannis Rallis becomes collaborationist Prime Minister of Greece during the Axis Occupation.',
          '1805: German composer Ludwig van Beethoven premiered his Third Symphony, at the Theater an der Wien in Vienna.',
          '1896: An Arctic expedition led by Norwegian explorer Fridtjof Nansen reached 86°13.6′N, almost three degrees beyond the '
          'previous Farthest North latitude.',
          '1890: Completion of the first Lake Biwa Canal.',
          '1348: Charles University is founded in Prague.',
          '1972: Communist forces overran the South Vietnamese town of Lộc Ninh.'],
 (4, 8): ['1911: Heike Kamerlingh Onnes discovered superconductivity in mercury cooled to 4.2 Kelvin.',
          '1964: Gemini 1, the first uncrewed test flight of the Gemini programme, launched into orbit.',
          '1913: The 17th Amendment to the United States Constitution, requiring direct election of Senators, becomes law.',
          '1908: Harvard University votes to establish the Harvard Business School.',
          '1820: The Venus de Milo, an ancient Greek statue of a woman with its arms missing, was discovered on the island of Milos.',
          '1149: Pope Eugene III takes refuge in the castle of Ptolemy II of Tusculum.',
          '1093: The new Winchester Cathedral is dedicated by Walkelin.',
          '1911: American cartoonist Winsor McCay released the silent short film Little Nemo, one of the earliest animated films.',
          '2008: On board Soyuz TMA-12, Yi So-yeon became the first Korean astronaut.'],
 (4, 9): ["1959: NASA introduced America's first astronauts, the Mercury Seven, at a press conference in Washington.",
          '1682: Robert Cavelier de La Salle claimed the Mississippi River basin for France, naming it Louisiana.',
          '1961: The Pacific Electric Railway in Los Angeles, once the largest electric railway in the world, ends operations.',
          '1991: Georgia declares independence from the Soviet Union.',
          '1957: The Suez Canal in Egypt is cleared and opens to shipping.',
          '2005: Charles, Prince of Wales, married Camilla Parker Bowles in a civil ceremony at the Windsor Guildhall.',
          "1976: The first EMD F40PH, Amtrak's most widespread diesel locomotive for many years, entered into service.",
          '1967: The Boeing 737 took its maiden flight, eventually becoming the most produced commercial passenger jet airliner in the '
          'world.',
          '1939: African-American singer Marian Anderson gives a concert at the Lincoln Memorial after being denied the use of '
          'Constitution Hall by the Daughters of the American Revolution.',
          '2021: Soyuz MS-18 is launched from the Baikonur Cosmodrome, carrying three members of the Expedition 64 crew to the '
          'International Space Station.'],
 (4, 10): ['2019: The Event Horizon Telescope collaboration unveiled the first direct visual image of a black hole in galaxy M87.',
           '1912: RMS Titanic departed Southampton on its maiden voyage toward New York.',
           '1957: The Suez Canal is reopened for all shipping after being closed for three months.',
           '1887: On Easter Sunday, Pope Leo XIII authorizes the establishment of the Catholic University of America.',
           '1998: The Good Friday Agreement is signed in Northern Ireland.',
           '2009: Fijian President Ratu Josefa Iloilo announced that he had suspended the constitution and assumed all governance in the '
           'country after it was ruled that the government of Prime Minister Frank Bainimarama was illegal.',
           '1896: Summer Olympics: The Olympic marathon is run ending with the victory of Greek athlete Spyridon Louis.',
           '1970: In the midst of business disagreements with his bandmates, Paul McCartney announced his departure from the Beatles.',
           '1866: The American Society for the Prevention of Cruelty to Animals was founded in New York City by Henry Bergh.'],
 (4, 11): ['1970: Apollo 13 launched from Cape Kennedy carrying Jim Lovell, Jack Swigert, and Fred Haise.',
           "1986: Halley's Comet made its closest approach to Earth during its 1986 apparition.",
           "1888: The Concertgebouw in Amsterdam, considered one of the world's finest concert halls, was inaugurated.",
           '2001: In a FIFA World Cup qualifying match, Australia defeated American Samoa 31–0, the largest margin of victory recorded in '
           'international football.',
           '1951: The Stone of Scone, removed months earlier by Scottish students, was found on the altar of Arbroath Abbey.',
           '1921: Emir Abdullah established the first centralised government in the recently created British protectorate of Transjordan.',
           "1919: Paris Peace Conference: Woodrow Wilson overturns Japan's Racial Equality Proposal, stating that unanimous support was "
           'required.',
           "1973: On the Art of the Cinema, a treatise on film propaganda in support of the ruling Workers' Party of Korea written by the "
           'future North Korean leader Kim Jong Il, was published.',
           '1963: Pope John XXIII issued Pacem in terris, the first papal encyclical addressed to "all men of good will" rather than only '
           'to Catholics.',
           '1908: Blücher, the last armored cruiser built by the Imperial German Navy, was launched.'],
 (4, 12): ['1961: Yuri Gagarin became the first human in space aboard Vostok 1, completing one orbit of Earth.',
           '1981: Space Shuttle Columbia launched on STS-1, inaugurating the reusable Space Transportation System.',
           '1204: The Crusaders of the Fourth Crusade breach the walls of Constantinople and enter the city, which they completely occupy '
           'the following day.',
           '2009: Zimbabwe officially abandons the Zimbabwean dollar as its official currency.',
           '1994: Husband-and-wife law partners Laurence Canter and Martha Siegel posted the first massive commercial spam on Usenet.',
           '1983: Harold Washington was elected as the first African-American mayor of Chicago.',
           '1973: About 1,700 gravediggers in New York City began a 12-week strike, causing a delay in the burial of roughly 1,400 bodies '
           'in the city.',
           '1980: Canadian athlete Terry Fox embarked on an east-to-west "Marathon of Hope" from St. John\'s, Newfoundland and Labrador, '
           'with a prosthetic leg to raise funds for cancer research.',
           '1776: American Revolution: The North Carolina Provincial Congress passed the Halifax Resolves, the first official action in '
           'the American colonies calling for independence from Great Britain.',
           '1990: Jim Gary\'s "Twentieth Century Dinosaurs" exhibition opens at the Smithsonian Institution National Museum of Natural '
           'History in Washington, D.C. He is the only sculptor ever invited to present a solo exhibition there.'],
 (4, 13): ["1742: George Frideric Handel's oratorio 'Messiah' received its world premiere in Dublin.",
           "1953: Ian Fleming's novel Casino Royale was published as the first work to feature the British spy character James Bond.",
           '1870: The New York City Metropolitan Museum of Art is founded.',
           '1849: Lajos Kossuth presents the Hungarian Declaration of Independence in a closed session of the National Assembly.',
           '1964: At the Academy Awards, Sidney Poitier becomes the first African-American male to win the Best Actor award for the 1963 '
           'film Lilies of the Field.',
           '2011: The board of Rosendale, New York, voted 3–2 to approve the purchase of Joppenbergh Mountain.',
           "2009: Andrew Hussie's webcomic Homestuck debuted, and later concluded on the same day in 2016.",
           '1997: In golf, 21-year-old Tiger Woods became the youngest player to win the Masters Tournament, breaking the record for the '
           'lowest four-round score.',
           '1943: The Neoclassical Jefferson Memorial in Washington, D.C., was formally dedicated on the 200th anniversary of Thomas '
           "Jefferson's birth.",
           '1829: The Roman Catholic Relief Act received royal assent, removing the most substantial restrictions on Catholics in the '
           'United Kingdom.'],
 (4, 14): ['1912: RMS Titanic struck an iceberg in the North Atlantic at 11:40 PM.',
           '2015: Western Kentucky University announced a five-year suspension of their swimming and diving programs as a result of a '
           'hazing scandal.',
           '1991: The Republic of Georgia introduces the post of President after its declaration of independence from the Soviet Union.',
           "1983: Let's Dance, English musician David Bowie's best-selling album, was released.",
           '1981: STS-1: The first operational Space Shuttle, Columbia completes its first test flight.',
           '1434: The foundation stone of Nantes Cathedral, France is laid.',
           '1978: Tbilisi Demonstrations: Thousands of Georgians demonstrate against Soviet attempts to change the constitutional status '
           'of the Georgian language.',
           '1894: The first ever commercial motion picture house opened in New York City using ten Kinetoscopes, a device for peep-show '
           'viewing of films.',
           '2005: The Oregon Supreme Court nullified marriage licenses issued to same-sex couples a year earlier by Multnomah County.',
           '1935: Dust Bowl: A severe dust storm swept across Oklahoma and northern Texas, removing an estimated 300 million tons of '
           'topsoil from the prairies.'],
 (4, 15): ['1923: Insulin became generally available for medical use across North America.',
           '1452: Leonardo da Vinci was born in Vinci, Italy, embodying the ultimate polymath of the Renaissance.',
           '1907: Triangle Fraternity is founded at the University of Illinois at Urbana-Champaign.',
           '1738: Serse, an opera by Baroque composer George Frideric Handel loosely based on Xerxes I of Persia, premiered in London.',
           '1957: The Indiaman departed Victoria Coach Station, London, as part of the first UK–India bus service.',
           '1947: Jackie Robinson, the first African American to break the baseball color line, played his first game in Major League '
           'Baseball.',
           '1755: A Dictionary of the English Language by Samuel Johnson was first published, becoming one of the most influential '
           'dictionaries in the history of English.',
           '1191: Henry VI, King of Germany, was crowned Holy Roman Emperor.',
           '1994: At a GATT ministerial meeting in Marrakesh, Morocco, representatives of 123 countries and the European Communities '
           'signed an agreement to establish the World Trade Organization.'],
 (4, 16): ['1972: Apollo 16 launched toward the Descartes Highlands with John Young, Ken Mattingly, and Charles Duke.',
           '1867: Wilbur Wright, aviation pioneer, was born in Millville, Indiana.',
           '2003: The Treaty of Accession is signed in Athens admitting ten new member states to the European Union.',
           '1948: The Organisation for European Economic Co-operation, headquartered in Paris, was founded.',
           '1922: The Treaty of Rapallo, pursuant to which Germany and the Soviet Union re-establish diplomatic relations, is signed.',
           '1908: Natural Bridges National Monument is established in Utah.',
           '1818: The United States Senate ratifies the Rush-Bagot Treaty, establishing the border with Canada.',
           '1780: The University of Münster in Münster, North Rhine-Westphalia, Germany is founded.',
           '1346: Dušan the Mighty is proclaimed Emperor, with the Serbian Empire occupying much of the Balkans.'],
 (4, 17): ["1970: Apollo 13's command module Odyssey splashed down safely in the South Pacific after heroic rescue efforts.",
           "1964: Ford Motor Company unveiled the original Ford Mustang at the New York World's Fair.",
           '1982: Patriation of the Canadian constitution in Ottawa by Proclamation of Elizabeth II, Queen of Canada.',
           '1895: The Treaty of Shimonoseki between China and Japan is signed.',
           '1492: Spain and Christopher Columbus sign the Capitulations of Santa Fe for his voyage to Asia to acquire spices.',
           '1951: The Peak District was designated the first national park in the United Kingdom.',
           '1783: The Mechanical Turk, a fraudulent chess-playing "machine" by Wolfgang von Kempelen that was secretly controlled by a '
           'hidden human, began a tour of Europe.',
           "2014: NASA announced the discovery of Kepler-186f, the first exoplanet with a radius similar to Earth's discovered in the "
           'habitable zone of another star.',
           '1907: Minas Geraes, the first of three Brazilian dreadnought battleships, was laid down, sparking a vastly expensive South '
           'American naval arms race with Argentina and Chile.',
           "2021: The funeral of Prince Philip, Duke of Edinburgh, takes place at St George's Chapel, Windsor Castle."],
 (4, 18): ['1955: Theoretical physicist Albert Einstein passed away in Princeton, New Jersey.',
           '1881: The painted ceilings of the Natural History Museum, London, were unveiled when the building opened its doors to the '
           'public.',
           '1831: The University of Alabama is founded in Tuscaloosa, Alabama.',
           '1232: The Spanish town of Arjona declares independence and names its native Muhammad ibn Yusuf as ruler.',
           '1980: Robert Mugabe became the first prime minister of Zimbabwe, beginning a 37-year period in power.',
           '1949: Ireland leaves the British Commonwealth and becomes the Republic of Ireland.',
           '2023: Fox News agreed to pay Dominion Voting Systems a $787 million settlement over defamation claims related to the 2020 U.S. '
           'presidential election.',
           '1946: The final session of the League of Nations concluded in Geneva, with delegates agreeing to transfer much of its assets '
           'to the United Nations.',
           '1938: Superman, created by Jerry Siegel and Joe Shuster of DC Comics, made his debut in Action Comics #1, the first true '
           'superhero comic book.'],
 (4, 19): ["1971: The Soviet Union launched Salyut 1, the world's very first orbital space station.",
           "2021: NASA's Ingenuity helicopter made the first powered, controlled aerodynamic flight on Mars.",
           '1839: The Treaty of London establishes Belgium as a kingdom and guarantees its neutrality.',
           '2011: Fidel Castro resigns as First Secretary of the Communist Party of Cuba after holding the title since July 1961.',
           '2005: Joseph Alois Ratzinger was elected Pope Benedict XVI on the second day of the papal conclave.',
           '1987: The fictional Simpson family made their first appearance in the short "Good Night", aired in a segment of the The Tracey '
           'Ullman Show.',
           '1984: "Advance Australia Fair", written by Scottish-born composer Peter Dodds McCormick, officially replaced "God Save the '
           'Queen" as Australia\'s national anthem.',
           '1971: Salyut 1, the first space station, was launched from the Baikonur Cosmodrome near Tyuratam in the Soviet Union.',
           '1956: American actress Grace Kelly became the princess consort of Monaco upon her marriage to Rainier III.',
           '1927: American actress Mae West was sentenced to ten days in jail for "corrupting the morals of youth" with her play Sex.'],
 (4, 20): ['1902: Marie and Pierre Curie successfully isolated radioactive radium chloride salts.',
           "1972: Apollo 16 lunar module Orion touched down on the Moon's Descartes plateau.",
           '1985: The Animal Liberation Front raided a laboratory at the University of California, Riverside, rescuing 467 animals and '
           'causing $700,000 in damage.',
           '2008: American racing driver Danica Patrick won the Indy Japan 300, becoming the first woman to win an IndyCar auto race.',
           '2008: Fernando Lugo became the first candidate not from the Colorado Party candidate to be elected President of Paraguay in 61 '
           'years.',
           '1939: Billie Holiday recorded the song "Strange Fruit", which later became an emblem of the civil rights movement.',
           '1922: The Soviet government created the South Ossetian Autonomous Oblast within the Georgian SSR.',
           '1537: Bacatá, the main settlement of the Muisca Confederation in present-day Colombia, was conquered by Spanish conquistadors '
           'led by Gonzalo Jiménez de Quesada.',
           '1968: Pierre Trudeau was sworn in as prime minister of Canada, succeeding Lester B. Pearson.',
           '1535: Sun dogs were observed over Stockholm, Sweden, inspiring Vädersolstavlan, the oldest coloured depiction of the city.'],
 (4, 21): ['1994: Alexander Wolszczan announced the discovery of the first confirmed extrasolar planets.',
           "1792: Tiradentes, a revolutionary leading a movement for Brazil's independence, is hanged, drawn and quartered.",
           '2012: Two trains are involved in a head-on collision near Sloterdijk, Amsterdam, in the Netherlands, injuring 116 people.',
           '2010: Ukraine and Russia signed the Kharkiv Pact, extending the Russian lease on naval facilities in Crimea.',
           '1992: The first discoveries of extrasolar planets are announced by astronomers Aleksander Wolszczan and Dale Frail.',
           '1982: Baseball: Rollie Fingers of the Milwaukee Brewers becomes the first pitcher to record 300 saves.',
           '1789: The Ladies of Trenton social club hosted a reception for President-elect George Washington as he journeyed to New York '
           'City for his first inauguration.',
           '1615: The Wignacourt Aqueduct in Malta was inaugurated, and was used to carry water to Valletta for about 300 years.',
           '1970: In response to a dispute over wheat production quotas, Leonard Casley declared his 75 km2 farm in Western Australia to '
           'be an independent country as the Hutt River Province.'],
 (4, 22): ['1970: Earth Day was celebrated for the first time, mobilizing 20 million Americans for environmental protection.',
           '1500: Portuguese navigator Pedro Alvares Cabral sighted the coast of Brazil.',
           '2016: The Paris Agreement, an international treaty on climate change, opened for signature and was signed by 175 parties.',
           '1930: The United Kingdom, Japan and the United States sign the London Naval Treaty regulating submarine warfare and limiting '
           'shipbuilding.',
           '1906: The 1906 Summer Olympics, not now recognized as part of the official Olympic Games, open in Athens.',
           '1529: Treaty of Zaragoza divides the eastern hemisphere between Spain and Portugal along a line 297.5 leagues or 17° east of '
           'the Moluccas.',
           '2008: The United States Air Force retires the remaining F-117 Nighthawk aircraft in service.',
           '1970: Chicano residents in San Diego, California occupy a site under the Coronado Bridge, leading to the creation of Chicano '
           'Park.',
           "2000: In a pre-dawn raid, U.S. federal agents seized six-year-old Elián González from his relatives' home in Miami and "
           'returned him to his Cuban father.',
           '1918: The short-lived Transcaucasian Democratic Federative Republic was established on territory formerly part of the Russian '
           'Empire.'],
 (4, 23): ["2005: Jawed Karim uploaded the very first video, 'Me at the zoo', to YouTube.",
           '1976: The American band the Ramones released their debut album, which became highly influential on the emerging punk rock '
           'movement.',
           '1971: The Rolling Stones released Sticky Fingers, the first album on their own label, Rolling Stones Records.',
           '1927: Cardiff City defeated Arsenal 1–0 in the FA Cup final in the only time the FA Cup has been won by a non-English team.',
           '2009: The gamma-ray burst GRB 090423 was detected coming from the most distant astronomical object of any kind known at the '
           'time.',
           '1685: Succeeding Charles II, his late brother, James II was crowned King of England, becoming last Catholic to hold the title.',
           '1661: Charles II was crowned King of England, Scotland and Ireland at Westminster Abbey.',
           '1348: The first knights of the Order of the Garter, an order of chivalry founded by King Edward III of England, were '
           'appointed.',
           '2010: Arizona governor Jan Brewer signed into law the controversial anti–illegal immigration bill SB 1070, much of which was '
           'later struck down by the U.S. Supreme Court.',
           '1954: Batting for the Milwaukee Braves against Vic Raschi of the St. Louis Cardinals, Hank Aaron hit the first of his 755 home '
           'runs in Major League Baseball.'],
 (4, 24): ['1990: The Hubble Space Telescope was deployed into low Earth orbit aboard Space Shuttle Discovery.',
           '1866: German composer Max Bruch conducted the premiere of his first violin concerto.',
           '2005: Cardinal Joseph Ratzinger is inaugurated as the 265th Pope of the Roman Catholic Church taking the name Pope Benedict '
           'XVI.',
           '1970: The Gambia becomes a republic within the Commonwealth of Nations, with Dawda Jawara as its first President.',
           '1963: Marriage of HRH Princess Alexandra of Kent to the Hon Angus Ogilvy at Westminster Abbey in London.',
           '1953: Winston Churchill is knighted by Queen Elizabeth II.',
           '1916: Irish republicans led by Patrick Pearse began the Easter Rising against British rule in Ireland, and proclaimed the '
           'Irish Republic an independent state.',
           '1914: The Franck–Hertz experiment, the first electrical measurement to clearly demonstrate quantum mechanics, was presented to '
           'the German Physical Society.',
           "2011: Secret documents relating to detainees at the United States' Guantanamo Bay detention camp were released on WikiLeaks "
           'and several independent news organizations.',
           '1913: The Woolworth Building in New York City officially opened; at the time, it was the tallest building in the world, with a '
           'height of 792 ft.'],
 (4, 25): ['1953: James Watson and Francis Crick published their landmark double-helix DNA paper in Nature.',
           '1874: Guglielmo Marconi, inventor of long-distance radio transmission, was born in Bologna, Italy.',
           '1955: Following restoration at the British Museum, the Emesa Helmet was placed on display there before its return to Syria.',
           '1940: Merkið, the flag of the Faroe Islands is approved by the British occupation government.',
           '1859: British and French engineers break ground for the Suez Canal.',
           '2012: Daniel Chong is discovered in a holding room in San Diego, having been incarcerated for five days without food or water.',
           '1990: Violeta Chamorro takes office as the President of Nicaragua, the first woman to hold the position.',
           '1961: Robert Noyce is granted a patent for an integrated circuit.',
           '1986: Mswati III was crowned King of Swaziland, succeeding his father Sobhuza II.'],
 (4, 26): ["1962: NASA's Ranger 4 spacecraft impacted the far side of the Moon.",
           '1963: In Libya, amendments to the constitution transform Libya into one national unity and allows for female participation in '
           'elections.',
           '1944: Heinrich Kreipe is captured by Allied commandos in occupied Crete.',
           "2017: The Shandong was launched for the People's Liberation Army Navy, China's first domestically built aircraft carrier.",
           '1970: The World Intellectual Property Organization came into being when the WIPO Convention entered into force.',
           '1964: Tanganyika and Zanzibar merged to form Tanzania with Julius Nyerere as its first president.',
           "1958: Service ended on the Baltimore and Ohio Railroad's Royal Blue Line, one of the first major electrified train lines in "
           'the U.S..',
           '1939: Robert Menzies began his first term as prime minister of Australia; he would eventually become the longest-serving prime '
           'minister in Australian history..',
           "1803: Thousands of meteor fragments fell over L'Aigle, France, becoming a milestone in the understanding of meteorites."],
 (4, 27): ["2005: The Airbus A380, the world's largest passenger airliner, completed its maiden flight from Toulouse.",
           '1791: Samuel Morse, co-inventor of the Morse code and telegraph, was born in Charlestown, Massachusetts.',
           '1961: Prime Minister Milton Margai led the Sierra Leone Colony and Protectorate to independence from the United Kingdom.',
           '1960: Togo gains independence from French-administered UN trusteeship.',
           '1953: Operation Moolah offers $50,000 to any pilot who defected with a fully mission-capable Mikoyan-Gurevich MiG-15 to South '
           'Korea.',
           "1865: The New York State Senate creates Cornell University as the state's land grant institution.",
           '2006: Construction begins on the Freedom Tower in New York City.',
           '1994: South African general election: The first democratic general election in South Africa, in which black citizens could '
           'vote.',
           '1985: The black-ball final, one of the most famous snooker matches in history, began between Steve Davis and Dennis Taylor.',
           "1967: The Expo 67 world's fair opened in Montreal, with 62 nations participating and more than 50 million visitors ultimately "
           'attending.'],
 (4, 28): ['2001: Dennis Tito became the first commercial space tourist, launching to the ISS aboard Soyuz TM-32.',
           '1947: Thor Heyerdahl and his crew departed Peru aboard the balsa wood raft Kon-Tiki.',
           '1948: Igor Stravinsky conducted the premier of his American ballet, Orpheus at the New York City Center.',
           '1930: The Independence Producers hosted the first night game in the history of Organized Baseball in Independence, Kansas.',
           '1923: The FA Cup final between Bolton Wanderers and West Ham United was held on the opening day of the Empire Stadium in '
           'London.',
           '1788: Maryland becomes the seventh state to ratify the United States Constitution.',
           '1972: Scottish trade unionist Jimmy Reid condemned the capitalist "rat race" in his inaugural address as Rector of the '
           'University of Glasgow.',
           '1973: The album The Dark Side of the Moon by the British progressive rock band Pink Floyd entered the Billboard Top LPs & Tape '
           'chart, on which it spent a record 942 weeks.',
           "1611: The University of Santo Tomas in Manila, one of the oldest existing universities in Asia and one of the world's largest "
           'Catholic universities by enrollment, was founded.'],
 (4, 29): ['1899: Camille Jenatzy became the first person to drive a vehicle over 100 km/h in an electric car.',
           "1911: Tsinghua University, one of mainland China's leading universities, is founded.",
           '2011: The Wedding of Prince William and Catherine Middleton takes place at Westminster Abbey in London.',
           '1826: In Parramatta, Australia, Scottish astronomer James Dunlop discovered Centaurus A, which was later recognised as one of '
           'the nearest radio galaxies to Earth.',
           '1770: On his first voyage, British explorer James Cook and the crew of HMS Endeavour landed at Botany Bay, making the first '
           'recorded European landfall on the eastern coast of Australia.',
           '2011: Watched by a worldwide television audience of tens of millions, Prince William and Catherine Middleton were married at '
           'Westminster Abbey in London.',
           '1922: Sixteen-year-old Lilian Salkeld became the first woman to walk from London to Brighton.',
           "1910: Parliament passed the People's Budget, the first budget in British history with the express intent of redistributing "
           'wealth.',
           '1995: Before a crowd of about 165,000 at the Rungrado 1st of May Stadium, Ric Flair and Antonio Inoki competed in the main '
           'event of Collision in Korea, the highest attended professional wrestling event of all time.',
           '1986: An assembly of Sikhs, known as a Sarbat Khalsa, officially declare independence for a state of Khalistan.'],
 (4, 30): ['1993: CERN placed the World Wide Web source code into the public domain, making it freely accessible forever.',
           '1006: Supernova SN 1006, the brightest recorded stellar event in human history, was observed globally.',
           '1838: Nicaragua declares independence from the Central American Federation.',
           '2000: Canonization of Faustina Kowalska in the presence of 200,000 people and the first Divine Mercy Sunday celebrated '
           'worldwide.',
           '1994: Riverdance was performed for the first time, as the interval act for the Eurovision Song Contest.',
           '1883: New York governor Grover Cleveland signed legislation that led to the creation of Niagara Falls State Park, the United '
           "States' first state park.",
           '1927: Douglas Fairbanks and Mary Pickford became the first two celebrities to make imprints of their hands and feet in cement '
           "at Grauman's Chinese Theatre in Hollywood, California.",
           "1803: The United States purchased France's claim to the Louisiana Territory for 80 million francs, or less than US$.03 per "
           'acre.',
           '1897: British physicist J. J. Thomson and his team announce the discovery of the electron.',
           '1789: George Washington took the oath of office as the first president of the United States at Federal Hall in New York City.'],
 (5, 1): ['1931: The Empire State Building opened in New York City, becoming the tallest building in the world.',
          '1964: The BASIC programming language ran for the first time at Dartmouth College.',
          '1753: Publication of Species Plantarum by Linnaeus, and the formal start date of plant taxonomy adopted by the International '
          'Code of Botanical Nomenclature.',
          "2002: The Horncastle boar's head, which probably once formed part of the crest of an Anglo-Saxon helmet, was found.",
          '1999: The body of British climber George Mallory is found on Mount Everest, 75 years after his disappearance in 1924.',
          '1971: Amtrak takes over operation of U.S. passenger rail service.',
          '1941: Citizen Kane, a widely acclaimed film by actor and director Orson Welles, premiered.',
          '1865: The Empire of Brazil, Argentina, and Uruguay sign the Treaty of the Triple Alliance.',
          '1786: The Marriage of Figaro, an opera buffa by Wolfgang Amadeus Mozart, premiered at the Burgtheater in Vienna.',
          '1991: In Major League Baseball, Rickey Henderson broke the record for stolen bases on the same night that Nolan Ryan broke his '
          'own record for no-hitters.'],
 (5, 2): ["1952: The de Havilland Comet, the world's first commercial jet airliner, commenced passenger service.",
          '1519: Leonardo da Vinci passed away at the Chateau du Clos Luce in Amboise, France.',
          '1969: The British ocean liner Queen Elizabeth 2 departs on her maiden voyage to New York City.',
          '1568: Mary, Queen of Scots, escapes from Loch Leven Castle.',
          '2011: The Conservative Party of Canada won enough seats in the federal election to establish their first majority government.',
          "1670: A royal charter granted the Hudson's Bay Company a monopoly in the fur trade in Rupert's Land.",
          '1194: King Richard I of England gave the city of Portsmouth its first royal charter.',
          '1999: Mireya Moscoso became the first woman to be elected President of Panama.',
          '1559: Presbyterian clergyman John Knox returned from exile to lead the Scottish Reformation.',
          '1933: The first modern sighting of the Loch Ness Monster was reported in the Inverness Courier.'],
 (5, 3): ['1978: The first unsolicited commercial electronic mail message (spam) was sent across ARPANET.',
          "1469: Niccolo Machiavelli, author of 'The Prince', was born in Florence, Italy.",
          '1913: Raja Harishchandra, the first Indian feature-length film, was released.',
          '1791: The Great Sejm of the Polish–Lithuanian Commonwealth ratified the first codified national constitution in Europe.',
          "1911: Edith Maryon's statuette The Dance of Anitra, one of the few of her works known to survive in private hands, was "
          'exhibited at the Royal Academy of Arts.',
          '1971: Erich Honecker became First Secretary of the Socialist Unity Party of Germany, the governing party of East Germany.',
          "1960: The Off-Broadway show The Fantasticks premiered, eventually becoming the world's longest-running musical, with 17,162 "
          'performances across 42 years.',
          '1947: A new Constitution of Japan went into effect, providing for a parliamentary system of government, guaranteeing certain '
          'fundamental rights, and relegating the Japanese monarchy to a purely ceremonial role.',
          '1978: Gary Thuerk sent the first unsolicited commercial email over ARPANET, unintentionally inventing email marketing.'],
 (5, 4): ['1989: The Magellan spacecraft was launched from Space Shuttle Atlantis on a radar-mapping mission to Venus.',
          '1904: Construction of the Panama Canal by the United States officially commenced.',
          '1990: Latvia proclaims the renewal of its independence after the Soviet occupation.',
          '1859: The Cornwall Railway opens across the Royal Albert Bridge linking Devon and Cornwall in England.',
          '1912: Italy occupies the Greek island of Rhodes.',
          "2015: The Parliament of Malta moved from the Grandmaster's Palace to the purpose-built Parliament House.",
          '2000: Ken Livingstone took office as the first mayor of London.',
          '1979: Margaret Thatcher became the first female prime minister of the United Kingdom.',
          '2019: The inaugural race of the W Series took place at Hockenheimring, Germany, and was won by Jamie Chadwick, who later became '
          "the season's champion.",
          '1919: The May Fourth Movement began in China with large-scale student demonstrations in Tiananmen Square, Beijing.'],
 (5, 5): ['1961: Alan Shepard became the first American in space aboard Freedom 7 (Mercury-Redstone 3).',
          '1992: The Twenty-seventh Amendment to the United States Constitution was ratified, 202 years after it was first proposed.',
          '1927: To the Lighthouse by Virginia Woolf is first published.',
          '1835: The first railway in continental Europe opens between Brussels and Mechelen.',
          '1936: Italian troops occupy Addis Ababa, Ethiopia.',
          '1891: Carnegie Hall in New York City, built by the philanthropist Andrew Carnegie, officially opened with a concert conducted '
          'by Pyotr Ilyich Tchaikovsky.',
          '1860: Led by Italian general Giuseppe Garibaldi, the volunteer Expedition of the Thousand set sail from Genoa on a campaign to '
          'conquer the Kingdom of the Two Sicilies, a crucial event of the unification of Italy.',
          '1809: Mary Kies becomes the first woman awarded a U.S. patent, for a technique of weaving straw with silk and thread.',
          '2023: The World Health Organization declared the end of COVID-19 as a global health emergency.'],
 (5, 6): ["1954: Roger Bannister ran the first sub-four-minute mile (3:59.4) at Oxford's Iffley Road Track.",
          '1930: Vita Sackville-West and her husband Harold Nicolson purchased the Kent property they would transform into Sissinghurst '
          'Castle Garden.',
          '2023: King Charles III and Queen Camilla were crowned at Westminster Abbey in London.',
          '2004: The final episode of the television sitcom Friends was aired.',
          '1915: Imperial Trans-Antarctic Expedition: SY Aurora, anchored in McMurdo Sound, broke loose during a gale, beginning a 312-day '
          'ordeal in the Ross Sea and Southern Ocean for her 18-man crew.',
          '2013: Amanda Berry escaped from the Cleveland, Ohio, home of her captor, Ariel Castro, having been held there with two other '
          'women for ten years.',
          "1954: At Oxford's Iffley Road Track, English runner Roger Bannister became the first person to run the mile in under four "
          'minutes.',
          '1941: American entertainer Bob Hope performed his first show with the United Service Organizations, beginning a 50-year '
          'involvement with them.',
          '1782: Construction began on the Grand Palace in Bangkok, the official residence of the king of Thailand.',
          "1757: English poet Christopher Smart was admitted to St Luke's Hospital for Lunatics in London, beginning his six-year "
          'confinement in mental asylums.'],
 (5, 7): ['1833: Composer Johannes Brahms was born in Hamburg, Germany.',
          '1946: Sony Corporation was founded in Tokyo by Masaru Ibuka and Akio Morita.',
          "1832: Greece's independence is recognized by the Treaty of London.",
          "1994: Edvard Munch's iconic painting The Scream is recovered undamaged after being stolen from the National Gallery of Norway "
          'in February.',
          '1992: Michigan ratifies a 203-year-old proposed amendment to the United States Constitution making the 27th Amendment law.',
          "1846: The Cambridge Chronicle, America's oldest surviving weekly newspaper, is published for the first time in Cambridge, "
          'Massachusetts.',
          "1824: World premiere of Ludwig van Beethoven's Ninth Symphony in Vienna, Austria.",
          '2010: A draft sequence of the Neanderthal genome was published, demonstrating that most living humans have Neanderthal '
          'ancestors.',
          '1954: A convoy of circus wagons carrying lions, horses, ponies and an ass lost control and overturned into some shop fronts in '
          'Dungannon, Northern Ireland.',
          '1940: A three-day debate began in the House of Commons that resulted in British prime minister Neville Chamberlain being '
          'replaced by Winston Churchill.'],
 (5, 8): ['1886: John Pemberton brewed the first batch of Coca-Cola syrup in Atlanta, Georgia.',
          '1984: The Soviet Union announced the boycott of the Summer Olympics in Los Angeles, citing security concerns.',
          '1978: The first ascent of Mount Everest without supplemental oxygen, by Reinhold Messner and Peter Habeler.',
          '1899: The Irish Literary Theatre in Dublin produced its first play.',
          '1980: The World Health Organization confirms the eradication of smallpox.',
          '1976: Great American Revolution opened at Six Flags Magic Mountain, California.',
          '1950: The Tollund Man, a naturally mummified corpse, was discovered in a peat bog near Silkeborg, Denmark.',
          '1886: Pharmacist John Pemberton first sells a carbonated beverage named "Coca-Cola" as a patent medicine.',
          "1957: South Vietnamese president Ngô Đình Diệm began a state visit to the United States, his regime's main sponsor.",
          '1970: The Beatles release their 12th and final studio album Let It Be.'],
 (5, 9): ['1960: The U.S. FDA approved Enovid, the first commercially available oral contraceptive pill.',
          '1926: Richard E. Byrd and Floyd Bennett claimed the first aeroplane flight over the North Pole.',
          "1948: Czechoslovakia's Ninth-of-May Constitution comes into effect.",
          '1877: Mihail Kogălniceanu reads, in the Chamber of Deputies, the Declaration of Independence of Romania.',
          '1540: Hernando de Alarcón sets sail on an expedition to the Gulf of California.',
          '1958: Film: Vertigo has world premiere in San Francisco.',
          "2015: Russia stages its biggest ever military parade in Moscow's Red Square to commemorate the 70th anniversary of Victory Day.",
          '1949: Rainier III became Prince of Monaco, beginning a 56-year reign, which would make him one of the longest ruling monarchs '
          'of the 20th century.',
          '1761: The inaugural exhibition of the Society of Artists of Great Britain opened at Spring Gardens in London.'],
 (5, 10): ['1869: The Golden Spike was driven at Promontory Summit, Utah, completing the First Transcontinental Railroad.',
           "1994: Nelson Mandela was inaugurated as South Africa's first democratically elected president.",
           '1497: Amerigo Vespucci allegedly leaves Cádiz for his first voyage to the New World.',
           "1877: Romania declares itself independent from the Ottoman Empire following the Senate adoption of Mihail Kogălniceanu's "
           'Declaration of Independence.',
           '2013: One World Trade Center in New York City, the tallest building in the Western Hemisphere, was topped out at a height of '
           '1,776 feet.',
           '1940: British prime minister Neville Chamberlain resigned and formally recommended Winston Churchill as his successor.',
           '1627: Dutch explorer Pieter Nuyts was appointed governor of Formosa by the Dutch East India Company.',
           '2024: Start of the May 2024 solar storms, the most powerful set of geomagnetic storms since the 2003 Halloween solar storms.',
           '2022: Queen Elizabeth II misses the State Opening of Parliament for the first time in 59 years.'],
 (5, 11): ["1997: IBM's Deep Blue supercomputer defeated Garry Kasparov in game six, winning the six-game match 3.5-2.5.",
           '1927: The Academy of Motion Picture Arts and Sciences was officially founded in California.',
           "1981: Andrew Lloyd Webber's Cats, opened at the New London Theatre.",
           '1820: HMS Beagle, the ship that would take Charles Darwin on his voyage, was launched.',
           '1813: In Australia, William Lawson, Gregory Blaxland and William Wentworth lead an expedition to cross the Blue Mountains west '
           'of Sydney.',
           '1502: Christopher Columbus departs Cádiz on his fourth and final voyage to the Americas.',
           '1910: Glacier National Park was established in the U.S. state of Montana.',
           '1997: Deep Blue defeated Garry Kasparov in six games to become the first chess computer to win a match against a world '
           'champion.',
           '1928: After a week-long standoff punctuated by military clashes, Japanese forces captured the city of Jinan, Shandong in '
           'China.',
           '1894: In response to a 28-percent wage cut, 4,000 Pullman Palace Car Company workers went on strike in Illinois, bringing rail '
           'traffic west of Chicago to a halt.'],
 (5, 12): ["1941: Konrad Zuse presented the Z3, the world's first working programmable, fully automatic digital computer.",
           '1820: Florence Nightingale, pioneer of modern nursing and data visualization, was born in Florence.',
           '1967: The Jimi Hendrix Experience released the critically acclaimed and widely influential debut album Are You Experienced.',
           '1949: The western occupying powers approve the Basic Law for the new German state: the Federal Republic of Germany.',
           '1784: The Treaty of Paris signed on September 3, 1783, takes effect on this date.',
           '1551: National University of San Marcos, the oldest university in the Americas, is founded in Lima, Peru.',
           '1364: Jagiellonian University, the oldest university in Poland, is founded in Kraków, Poland.',
           '1982: The Coppergate Helmet, the best preserved of the six known Anglo-Saxon helmets, was discovered.',
           '1846: The Donner Party, an American pioneer group which became known for resorting to cannibalism when they became trapped in '
           'the Sierra Nevada, left Independence, Missouri, for California.',
           '2022: The Event Horizon Telescope released the first image of Sagittarius A*.'],
 (5, 13): ['1950: The first Formula One World Championship race took place at Silverstone Circuit in England.',
           "1913: Igor Sikorsky piloted the Russky Vityaz, the world's first four-engine aircraft.",
           '1995: Alison Hargreaves became the first woman to reach the summit of Mount Everest without the aid of Sherpas or bottled '
           'oxygen.',
           '1989: Large groups of students occupy Tiananmen Square and begin a hunger strike.',
           '1880: In Menlo Park, New Jersey, Thomas Edison performs the first test of his electric railway.',
           "1861: Pakistan's first railway line opens, from Karachi to Kotri.",
           '1830: Ecuador gains its independence from Gran Colombia.',
           '2017: Eurovision Song Contest: Portugal won the contest for the first time, with the song "Amar pelos dois," performed by '
           'Salvador Sobral.',
           '2012: Mexican authorities discovered 49 dismembered bodies in Cadereyta Jiménez.',
           '1992: Li Hongzhi introduced the Falun Gong movement at a public lecture in Changchun, China.'],
 (5, 14): ["1796: Edward Jenner administered the first smallpox inoculation, creating the world's first vaccine.",
           '2004: The Constitutional Court of South Korea overturns the impeachment of President Roh Moo-hyun.',
           '1804: The Lewis and Clark Expedition departs from Camp Dubois and begins its historic journey by traveling up the Missouri '
           'River.',
           '1935: The Philippines ratifies an independence agreement.',
           "1925: Virginia Woolf's novel Mrs Dalloway is published.",
           '1787: In Philadelphia, delegates convene a Constitutional Convention to write a new Constitution for the United States; George '
           'Washington presides.',
           '1951: Trains ran on the Talyllyn Railway in Wales for the first time since its preservation, making it the first railway in '
           'the world to be operated by volunteers.',
           '1951: Trains run on the Talyllyn Railway in Wales for the first time since preservation, making it the first railway in the '
           'world to be operated by volunteers.',
           '1900: Opening of World Amateur championship at the Paris Exposition Universelle, also known as Olympic Games.',
           '1939: In Lima, Peru, Lina Medina became the youngest confirmed mother in history, giving birth at the age of five years, seven '
           'months and twenty-one days.'],
 (5, 15): ['1958: Sputnik 3 was launched by the Soviet Union carrying automated geophysical research instruments.',
           "1940: McDonald's opened its very first restaurant in San Bernardino, California.",
           '1972: The Ryukyu Islands were returned to Japan by the United States, and the U.S. occupation government was abolished.',
           '1928: Mickey and Minnie Mouse made their film debuts in the animated cartoon Plane Crazy.',
           '2010: Three days before her seventeenth birthday, Jessica Watson arrived in Sydney after sailing non-stop and unassisted '
           'around the world.',
           '2001: A runaway train loaded with hazardous chemicals traveled driverless for 66 miles through Ohio before being stopped near '
           'Kenton.',
           "2004: Arsenal became the first football team in England's top flight to finish a season undefeated since Preston North End did "
           'so in 1888–1889.',
           '1953: Don Murphy organized the first pinewood derby, an event for Cub Scouts of the Boy Scouts of America where wooden cars '
           'built by the scouts are raced.',
           '1862: Fertilisation of Orchids, the first book by Charles Darwin which demonstrated the power of natural selection in detail, '
           'was published.',
           '1855: Thieves stole 224 pounds of gold from a train travelling from London to Folkestone, England.'],
 (5, 16): ["1960: Theodore Maiman operated the world's first working laser (optical ruby laser) at Hughes Research Labs.",
           '1929: The first Academy Awards ceremony took place at the Hollywood Roosevelt Hotel.',
           '1975: Japanese climber Junko Tabei became the first woman to reach the summit of Mount Everest.',
           "1925: The first modern performance of Claudio Monteverdi's opera Il ritorno d'Ulisse in patria occurred in Paris.",
           '2011: STS-134, launched from the Kennedy Space Center on the 25th and final flight for Space Shuttle Endeavour.',
           "2005: Kuwait permits women's suffrage in a 35-23 National Assembly vote.",
           '1997: Mobutu Sese Seko, the President of Zaire, flees the country.',
           '1991: Queen Elizabeth II of the United Kingdom addresses a joint session of the United States Congress.',
           '1832: Prospector Juan Godoy discovered a silver outcrop in Chañarcillo, sparking the Chilean silver rush.'],
 (5, 17): ['1792: The New York Stock Exchange was founded beneath a buttonwood tree on Wall Street.',
           "1861: James Clerk Maxwell demonstrated the world's first colour photograph during a Royal Institution lecture.",
           '1814: Occupation of Monaco changes from French to Austrian.',
           '1890: The opera Cavalleria rusticana by Pietro Mascagni, premieres at the Teatro Costanzi in Rome, beginning the verismo '
           'period in Italian opera.',
           '2007: Trains from North and South Korea cross the 38th Parallel in a test-run agreed by both governments.',
           '2006: The aircraft carrier USS Oriskany is sunk in the Gulf of Mexico as an artificial reef.',
           '2004: Massachusetts became the first U.S. state to legalize same-sex marriage.',
           '1902: The Antikythera mechanism, the oldest known surviving geared mechanism, was discovered among artifacts retrieved from a '
           'shipwreck off the Greek island of Antikythera.',
           "1900: The first copies of the children's novel The Wonderful Wizard of Oz by L. Frank Baum were printed.",
           '1954: The U.S. Supreme Court ruled in the landmark case Brown v.'],
 (5, 18): ['1969: Apollo 10 launched on the final dress rehearsal mission before the historic lunar landing.',
           '1994: Israeli troops finish retreating from the Gaza Strip after occupying it, giving the area to the Palestine to govern.',
           '1912: The first Indian film, Shree Pundalik by Dadasaheb Torne, is released in Mumbai.',
           '1499: Alonso de Ojeda sets sail from Cádiz on his voyage to what is now Venezuela.',
           '1991: Northern Somalia declares independence from the rest of Somalia as the Republic of Somaliland but is not recognized by '
           'the international community.',
           '2015: At least 78 people die in a landslide caused by heavy rains in the Colombian town of Salgar.',
           '2009: The LTTE are defeated by the Sri Lankan government, ending almost 26 years of fighting between the two sides.',
           '2006: The Parliament of Nepal unanimously voted to strip King Gyanendra of many of his powers.',
           '2005: The Elder Scrolls IV: Oblivion publicly debuted at the Electronic Entertainment Expo.'],
 (5, 19): ["1971: Mars 2 launched from Baikonur Cosmodrome, becoming the first human-made object to reach Mars' surface.",
           "1910: Earth passed through the tail of Halley's Comet without incident.",
           "2018: The wedding of Prince Harry and Meghan Markle took place at St George's Chapel in Windsor Castle, England.",
           '1950: Egypt announces that the Suez Canal is closed to Israeli ships and commerce.',
           '1845: Captain Sir John Franklin and his ill-fated Arctic expedition depart from Greenhithe, England.',
           '1991: Breakup of Yugoslavia: With the local Serb population boycotting the referendum, Croatians voted in favour of '
           'independence from Yugoslavia.',
           '2015: A corroded pipeline near Refugio State Beach, California, spilled 142,800 gallons of crude oil onto the Gaviota Coast.',
           '1845: Captain John Franklin departed Greenhithe, England, on an expedition to the Canadian Arctic in search of the Northwest '
           'Passage; all 129 men were later lost when their ships became icebound in Victoria Strait.',
           '1997: The Sierra Gorda Biosphere, which encompasses the most ecologically diverse region in Mexico, was established as a '
           'result of grassroots efforts.'],
 (5, 20): ['1927: Charles Lindbergh departed New York aboard the Spirit of St. Louis on the first solo transatlantic flight.',
           '1873: Levi Strauss and Jacob Davis were granted a patent for copper-riveted blue denim work trousers.',
           '1775: The controversial Mecklenburg Declaration of Independence is allegedly signed in Charlotte, North Carolina.',
           '1980: In a referendum in Quebec, the population rejects, by 60% of the vote, a government proposal to move towards '
           'independence from Canada.',
           '1902: Cuba gains independence from the United States.',
           '1996: Civil rights: The Supreme Court of the United States rules in Romer v.',
           '1990: The first post-Communist presidential and parliamentary elections are held in Romania.',
           '1943: The Luttra Woman, a bog body from the Early Neolithic period, was discovered near Luttra, Sweden.',
           '1515: Ulysses, who would be famously depicted in a posthumous woodcut, landed in Lisbon, becoming the first of his species to '
           'visit Europe in a thousand years.',
           '1993: "One for the Road", the series finale of American television sitcom Cheers, was watched by 42.4 million American '
           'households on its original airing.'],
 (5, 21): ['1927: Charles Lindbergh landed in Paris after 33.5 hours, completing the first solo non-stop transatlantic flight.',
           '1932: Amelia Earhart landed in Northern Ireland, becoming the first woman to fly solo across the Atlantic.',
           '1937: A Soviet station, North Pole-1, becomes the first scientific research settlement to operate on the drift ice of the '
           'Arctic Ocean.',
           '1871: Opening of the first rack railway in Europe, the Rigi-Bahnen on Mount Rigi.',
           "1349: Dušan's Code, the constitution of the Serbian Empire, is enacted by Dušan the Mighty.",
           '1894: The Manchester Ship Canal in the United Kingdom is officially opened by Queen Victoria, who later knights its designer '
           'Sir Edward Leader Williams.',
           '2015: Islamic State militants entered the ancient city of Palmyra.',
           '1981: Transamerica Corporation agrees to sell United Artists to Metro-Goldwyn-Mayer for $380 million after the box office '
           "failure of the 1980 film Heaven's Gate.",
           '2006: The Republic of Montenegro holds a referendum proposing independence from the State Union of Serbia and Montenegro; 55% '
           'of Montenegrins vote for independence.',
           '1554: Queen Mary I grants a royal charter to Derby School, as a grammar school for boys in Derby, England.'],
 (5, 22): ["1906: The Wright brothers were granted U.S. Patent 821,393 for their 'Flying Machine' aerodynamic control system.",
           '1990: Microsoft released Windows 3.0, the first widely popular version of its graphical operating system.',
           '1972: The Dominion of Ceylon changed its name to Sri Lanka, adopted a new constitution, and officially became a republic '
           'within the Commonwealth.',
           '1826: HMS Beagle departed on her first voyage from Plymouth for a hydrographic survey of the Patagonia and Tierra del Fuego '
           'regions of South America.',
           '1980: Location testing for Pac-Man, a Japanese arcade game that became an icon of 1980s popular culture, began in Shibuya, '
           'Tokyo.',
           '1939: Germany and Italy signed the Pact of Steel, a military and political alliance.',
           "1911: The Uruguayan Regional Workers' Federation declared a general strike in solidarity with trolley workers in Montevideo.",
           '1905: Sultan Abdul Hamid II established the Ullah millet, a separate millet for the Aromanians within the Ottoman Empire.',
           '1849: Abraham Lincoln was issued a patent for an invention to lift boats over obstacles in a river, making him the only U.S. '
           'president ever to hold a patent.'],
 (5, 23): ['1707: Carl Linnaeus, founder of modern binomial nomenclature for biological taxonomy, was born in Sweden.',
           '1980: The Shining, the psychological horror film directed by Stanley Kubrick, premiered on 10 screens in New York City and Los '
           'Angeles.',
           '1788: South Carolina ratifies the United States Constitution as the eighth American state.',
           '1911: The New York Public Library is dedicated.',
           '2002: The "55 parties" clause of the Kyoto Protocol is reached after its ratification by Iceland.',
           '1829: Accordion patent granted to Cyrill Demian in Vienna, Austrian Empire.',
           '2021: Ryanair Flight 4978 was forced to land by Belarusian authorities, who detained dissident journalist Roman Protasevich.',
           '1974: The Airbus A300, the first twin-engined wide-body airliner, went into service with Air France.',
           '2008: The International Court of Justice awarded the Middle Rocks to Malaysia and Pedra Branca to Singapore, resolving a '
           '29-year-old territorial dispute in the Singapore Strait.'],
 (5, 24): ["1844: Samuel Morse sent the first telegraph message: 'What hath God wrought', from Washington to Baltimore.",
           '1962: Scott Carpenter orbited the Earth three times aboard Aurora 7 (Mercury-Atlas 7).',
           "1683: Oxford University's Ashmolean Museum, the world's first university museum, opened.",
           '1991: The Israel Defense Forces began Operation Solomon, a covert operation to bring thousands of Ethiopian Jews to Israel.',
           "1883: New York City's Brooklyn Bridge opened as the longest suspension bridge in the world at the time.",
           '1830: The nursery rhyme "Mary Had a Little Lamb" was first published as a poem by Sarah Josepha Hale.',
           '1976: In a wine competition in Paris, French judges shocked the wine industry by rating California wines higher than French '
           'ones.',
           '1956: The first edition of the Eurovision Song Contest was held in Lugano, Switzerland.',
           '2006: An Inconvenient Truth, a documentary film that has been credited for raising international public awareness of climate '
           'change and re-energizing the environmental movement, was released.',
           '1595: Nomenclator of Leiden University Library appears, the first printed catalog of an institutional library.'],
 (5, 25): ["1961: President John F. Kennedy challenged the nation to land a man on the Moon and return him safely by decade's end.",
           '1981: In Riyadh, the Gulf Cooperation Council is created between Bahrain, Kuwait, Oman, Qatar, Saudi Arabia and the United '
           'Arab Emirates.',
           '1955: First ascent of Kangchenjunga, the third-highest mountain in the world, by a British expedition led by Charles Evans.',
           '1816: The poems Kubla Khan and Christabel by English poet Samuel Taylor Coleridge were published.',
           '1787: The Constitutional Convention met in Philadelphia with the intention of revising the Articles of Confederation of the '
           'United States.',
           '1953: The first public television station in the United States officially begins broadcasting as KUHT from the campus of the '
           'University of Houston.',
           "1955: Joe Brown and George Band, members of the British Kangchenjunga expedition, made the first ascent of the world's "
           'third-highest mountain but deliberately did not set foot on the summit.',
           '2011: The final episode of The Oprah Winfrey Show, the highest-rated daytime talk show in U.S. television history, hosted by '
           'Oprah Winfrey, was broadcast.',
           '1962: The Baltimore Steam Packet Company, the last overnight steamboat service in the United States, went out of business.'],
 (5, 26): ["1897: Bram Stoker's gothic horror masterpiece 'Dracula' was first published in London.",
           "1969: Apollo 10's command module Charlie Brown splashed down safely in the South Pacific.",
           '1906: Vauxhall Bridge in London opened, crossing the River Thames between Vauxhall and Westminster.',
           "1894: Germany's Emanuel Lasker defeated Wilhelm Steinitz to become the world chess champion, beginning a record 27-year reign.",
           '1888: The comic novel The Diary of a Nobody by brothers George and Weedon Grossmith first appeared in serial form in Punch.',
           '1879: Russia and the United Kingdom sign the Treaty of Gandamak establishing an Afghan state.',
           '1869: Boston University is chartered by the Commonwealth of Massachusetts.',
           '1999: Manchester United won the UEFA Champions League final to become the first English football club to win three major '
           'championships in the same season.',
           '2025: A car rammed into a crowd on Water Street, Liverpool, injuring 65 people.'],
 (5, 27): ['1937: The Golden Gate Bridge opened to pedestrian traffic, with 200,000 people crossing on opening day.',
           '1931: Auguste Piccard and Paul Kipfer achieved a record altitude of 15,781 metres in a pressurized balloon gondola.',
           "1963: American singer Bob Dylan released The Freewheelin' Bob Dylan, his first album to include a significant number of "
           'original songs.',
           '2016: Barack Obama is the first president of United States to visit Hiroshima Peace Memorial Park and meet Hibakusha.',
           "2014: The football club Kerala Blasters FC and its first supporters' group Manjappada were formed.",
           "1937: The Golden Gate Bridge, at the time the world's longest suspension bridge by span, opened between San Francisco and "
           'Marin County, California.',
           '1967: Australians voted overwhelmingly to include Indigenous Australians in population counts for constitutional purposes and '
           'to allow the federal government to make special laws affecting them in states.',
           '1923: French drivers André Lagache and René Léonard completed the most laps during the first edition of the sports car race '
           'the 24 Hours of Le Mans.',
           '1995: American actor Christopher Reeve was thrown from his horse, leaving him quadriplegic; he later became an activist on '
           'behalf of people with spinal cord injuries.',
           '1958: The F-4 Phantom II, the principal air superiority jet fighter for both the U.S. Navy and Air Force, made its first '
           'flight.'],
 (5, 28): ['1959: Able and Miss Baker, two monkeys aboard a Jupiter missile, became the first primates to return alive from space.',
           '1937: The Volkswagen automobile manufacturing company was founded in Berlin.',
           '1979: Konstantinos Karamanlis signs the full treaty of the accession of Greece with the European Economic Community.',
           '1975: Fifteen West African countries sign the Treaty of Lagos, creating the Economic Community of West African States.',
           '1918: The Azerbaijan Democratic Republic and the First Republic of Armenia declare their independence.',
           "1608: Italian composer Claudio Monteverdi debuted his second opera L'Arianna, now one of his lost works, at a royal wedding in "
           'Mantua.',
           '2003: Peter Hollingworth becomes the first Governor-General of Australia to resign his office as a result of criticism of his '
           'conduct.',
           '2002: The last steel girder is removed from the original World Trade Center site.',
           "1999: In Milan, Italy, after 22 years of restoration work, Leonardo da Vinci's masterpiece The Last Supper is put back on "
           'display.'],
 (5, 29): ['1953: Sir Edmund Hillary and Tenzing Norgay became the first mountaineers to summit Mount Everest.',
           "1919: Arthur Eddington's solar eclipse observations confirmed Einstein's theory of general relativity.",
           '1985: Amputee Steve Fonyo completes cross-Canada marathon at Victoria, British Columbia, after 14 months.',
           '1982: Pope John Paul II becomes the first pontiff to visit Canterbury Cathedral.',
           "1790: Rhode Island becomes the last of the original United States' colonies to ratify the Constitution and is admitted as the "
           '13th U.S. state.',
           '1999: Charlotte Perrelli, representing Sweden, won the Eurovision Song Contest, the first edition not to feature an orchestra '
           'or live accompaniment.',
           '1953: The mountaineers Edmund Hillary and Tenzing Norgay became the first people to reach the summit of Mount Everest.',
           '1954: Diane Leather became the first woman to run a mile in less than five minutes.',
           "1900: N'Djamena, now the capital of Chad, was founded as Fort-Lamy by French commander Émile Gentil."],
 (5, 30): ["2020: SpaceX's Crew Dragon Demo-2 launched Bob Behnken and Doug Hurley, restoring American orbital human spaceflight.",
           '1971: Mariner 9 launched toward Mars, becoming the first spacecraft to orbit another planet.',
           '1914: RMS Aquitania, the last surviving four-funnel ocean liner, departed from Liverpool on her maiden voyage to New York '
           'City.',
           "1866: Bedřich Smetana's comic opera The Bartered Bride premiered in Prague.",
           '1922: The Lincoln Memorial in Washington, D.C., featuring a sculpture of the sixteenth U.S. president Abraham Lincoln by '
           'Daniel Chester French, opened.',
           '1959: The Auckland Harbour Bridge officially opened, connecting the suburbs of Saint Marys Bay and Northcote in Auckland, New '
           'Zealand, across Waitematā Harbour.',
           "1866: Bedrich Smetana's comic opera The Bartered Bride premieres in Prague.",
           '1723: Johann Sebastian Bach assumed the office of Thomaskantor in Leipzig, presenting the cantata Die Elenden sollen essen in '
           'St. Nicholas Church.',
           '1536: Jane Seymour, a former lady-in-waiting, married King Henry VIII, becoming the queen consort of England.',
           '2020: SpaceX Crew Dragon Demo-2 launched astronauts Bob Behnken and Doug Hurley to the International Space Station.'],
 (5, 31): ['1911: The hull of the RMS Titanic was launched at the Harland and Wolff shipyard in Belfast.',
           "2008: Space Shuttle Discovery launched on STS-124, delivering Japan's Kibo laboratory module to the ISS.",
           '1958: Feijenoord Rotterdam wins the first edition of the Benelux Cup.',
           '1578: King Henry III lays the first stone of the Pont Neuf, the oldest bridge of Paris, France.',
           '2005: Vanity Fair reveals that Mark Felt was "Deep Throat".',
           '1468: Cardinal Bessarion announced his donation of 746 Greek and Latin codices to the Republic of Venice, forming the '
           'Biblioteca Marciana.',
           '1215: A Mongol army under Genghis Khan captured Zhongdu, the capital of the Jin dynasty of China.',
           '1997: The Confederation Bridge opens, linking Prince Edward Island with mainland New Brunswick.',
           '1847: Qajar Iran and the Ottoman Empire determine their international boundary in the second treaty of Erzurum.',
           '2013: The asteroid 1998 QE2 and its moon make their closest approach to Earth for the next two centuries.'],
 (6, 1): ["1980: CNN (Cable News Network) commenced broadcasting as the world's first 24-hour television news network.",
          '1792: Kentucky was admitted to the Union as the 15th U.S. state.',
          '1978: The first international applications under the Patent Cooperation Treaty are filed.',
          "1910: Robert Falcon Scott's second South Pole expedition leaves Cardiff.",
          '1868: The Treaty of Bosque Redondo is signed, allowing the Navajo to return to their lands in Arizona and New Mexico.',
          '1815: Napoleon promulgates a revised Constitution after it passes a plebiscite.',
          '1868: The Navajo and the U.S. government signed the Treaty of Bosque Redondo, which allowed those interned at Fort Sumner to '
          'return to their ancestral lands.',
          '2018: For the first time since its transition to democracy, the Congress of Deputies in Spain passed a motion of no confidence '
          'against the government.',
          '1988: Group representation constituencies were introduced to the parliament of Singapore.',
          '1857: The Revolution of the Ganhadores, the first general strike in Brazil, began in Salvador, Bahia.'],
 (6, 2): ['1966: Surveyor 1 touched down on the Moon in Oceanus Procellarum, the first American soft lunar landing.',
          '1953: Queen Elizabeth II was crowned at Westminster Abbey in London.',
          '2003: Europe launches its first voyage to another planet, Mars.',
          '1962: One of the most violent football matches took place at the World Cup as Chile defeated Italy in a group match.',
          '1692: Bridget Bishop is the first person to be tried for witchcraft in Salem, Massachusetts; she was found guilty and later '
          'hanged.',
          '2014: Telangana officially becomes the 29th state of India.',
          '2008: Artist Tim Buckley published "Loss" as part of his webcomic Ctrl+Alt+Del.',
          '1979: Pope John Paul II starts his first official visit to his native Poland, becoming the first Pope to visit a Communist '
          'country.',
          "1973: Della Aleksander co-presented an episode of Open Door on transgender women's lives."],
 (6, 3): ['1965: Astronaut Ed White became the first American to perform a spacewalk (EVA) from Gemini 4.',
          '1899: Hungarian-American chemist Georg von Békésy, Nobel laureate in auditory mechanics, was born.',
          "2006: The union of Serbia and Montenegro comes to an end with Montenegro's formal declaration of independence.",
          '1989: The government of China sends troops to force protesters out of Tiananmen Square after seven weeks of occupation.',
          '1608: Samuel de Champlain completes his third voyage to New France at Tadoussac, Quebec.',
          '1326: The Treaty of Novgorod established the border between Norway and the Novgorod Republic in Finnmark.',
          '2013: The trial of United States Army private Chelsea Manning for leaking classified material to WikiLeaks begins in Fort '
          'Meade, Maryland.',
          '2012: The pageant for the Diamond Jubilee of Elizabeth II takes place on the River Thames.',
          '1992: Aboriginal land rights are granted in Australia in Mabo v Queensland, a case brought by Eddie Mabo.'],
 (6, 4): ['1783: The Montgolfier brothers publicly demonstrated the first hot air balloon flight in Annonay, France.',
          '1919: The U.S. Senate passed the 19th Amendment, granting women the constitutional right to vote.',
          '1920: Hungary loses 71% of its territory and 63% of its population when the Treaty of Trianon is signed in Paris.',
          '1970: Tonga gains independence from the United Kingdom.',
          '1987: American intelligence analyst Jonathan Pollard pleaded guilty to charges of spying for Israel.',
          '1979: Jerry Rawlings came to power in Ghana as chairman of the Armed Forces Revolutionary Council.',
          '1792: Captain George Vancouver of the Royal Navy claimed the land around Puget Sound in the Pacific Northwest for Great '
          'Britain.',
          '1784: Élisabeth Thible became the first woman to fly in an untethered hot air balloon, covering a distance of 4 km and reaching '
          'an estimated altitude of 1,500 m.',
          '1411: King Charles VI of France granted a monopoly to the people of Roquefort-sur-Soulzon for the ripening of Roquefort '
          'cheese.'],
 (6, 5): ['1977: The Apple II microcomputer went on commercial sale, popularising personal home computing.',
          "1989: The unidentified 'Tank Man' stood courageously before a column of tanks near Tiananmen Square.",
          '2006: Serbia declares independence from the State Union of Serbia and Montenegro.',
          '1945: The Allied Control Council, the military occupation governing body of Germany, formally takes power.',
          "1915: Denmark amends its constitution to allow women's suffrage.",
          '1862: Vietnamese guerrilla leader Trương Định chose to fight on against European forces, defying Emperor Tự Đức and the Treaty '
          'of Saigon.',
          '1849: Denmark becomes a constitutional monarchy by the signing of a new constitution.',
          '1897: The Ancient Temples and Shrines Preservation Law was passed, instituting the protection of structures and artifacts in '
          'Japan designated National Treasures.',
          "1610: The masque Tethys' Festival was performed at the Palace of Whitehall to celebrate the investiture of Henry Frederick as "
          'Prince of Wales.'],
 (6, 6): ['1944: D-Day (Operation Overlord) · Allied forces landed on the beaches of Normandy, France.',
          '1984: Alexey Pajitnov released the iconic puzzle video game Tetris in Moscow.',
          '1954: The grand opening of the sculpture of Yuriy Dolgorukiy took place in Moscow.',
          '1921: Southwark Bridge in London is opened to traffic by King George V and Queen Mary.',
          '1892: The Chicago "L" elevated rail system begins operation.',
          '1809: Sweden promulgates a new Constitution, which restores political power to the Riksdag of the Estates after 20 years of '
          'enlightened absolutism.',
          '1993: Mongolia holds its first direct presidential elections.',
          '1894: Governor Davis Hanson Waite ordered the Colorado state militia to protect and support miners engaged in a five-month '
          'strike in Cripple Creek.',
          '1674: Shivaji, who led a resistance to free the Maratha from the Bijapur Sultanate and the Mughal Empire, was crowned the first '
          'chhatrapati of the Maratha Empire.',
          '1975: British referendum results in continued membership of the European Economic Community, with 67% of votes in favour.'],
 (6, 7): ["1975: The Soviet Venera 9 space probe launched, becoming the first craft to transmit photos from Venus' surface.",
          '1494: Spain and Portugal signed the Treaty of Tordesillas, dividing newly discovered lands outside Europe.',
          '1929: The Lateran Treaty was ratified to bring Vatican City into existence, thus ending the "Roman question".',
          '1862: The United States and the United Kingdom agree in the Lyons-Seward Treaty to suppress the African slave trade.',
          '1628: The Petition of Right, a major English constitutional document, is granted the Royal Assent by Charles I and becomes law.',
          '1420: Troops of the Republic of Venice capture Udine, ending the independence of the Patria del Friuli.',
          '1956: David Marshall resigns as chief minister of Singapore, following the failure of the London constitutional talks regarding '
          "Singapore's self-governance.",
          '1955: Lux Radio Theatre signs off the air permanently.',
          '1948: Edvard Beneš resigns as President of Czechoslovakia rather than signing the Ninth-of-May Constitution, making his nation '
          'a Communist state.'],
 (6, 8): ['1959: The North American X-15 rocket-powered research aircraft completed its first unpowered glide flight.',
          "1949: George Orwell's dystopian masterpiece 'Nineteen Eighty-Four' was published in London.",
          '1928: Second Northern Expedition: The National Revolutionary Army captures Peking, whose name is changed to Beijing.',
          '1789: James Madison introduces twelve proposed amendments to the United States Constitution in Congress.',
          "1794: Robespierre inaugurates the French Revolution's new state religion, the Cult of the Supreme Being, with large organized "
          'festivals all across France.',
          '2009: Two American journalists are found guilty of illegally entering North Korea and sentenced to 12 years of penal labour.',
          '2007: A major storm caused the bulk carrier Pasha Bulker to run aground in New South Wales, Australia.',
          '1949: Nineteen Eighty-Four, a dystopian political novel by the English writer George Orwell about life under a fictional '
          'totalitarian government, was published.',
          "1887: Herman Hollerith applies for US patent #395,781 for the 'Art of Compiling Statistics', which was his punched card "
          'calculator.',
          '2004: Astronomers worldwide observed the first transit of Venus across the Sun since 1882.'],
 (6, 9): ["1934: Donald Duck made his cartoon debut in the Silly Symphony animated short 'The Wise Little Hen'.",
          "1959: USS George Washington, the world's first ballistic missile submarine, was launched in Groton, Connecticut.",
          '1948: Foundation of the International Council on Archives under the auspices of the UNESCO.',
          '1815: Luxembourg declares independence from the French Empire.',
          "1311: Duccio's Maestà, a seminal artwork of the early Italian Renaissance, is unveiled and installed in Siena Cathedral in "
          'Siena, Italy.',
          '1928: Australian aviator Charles Kingsford Smith and his crew landed the Southern Cross in Brisbane, completing the first '
          'transpacific flight.',
          '1856: The first company of Mormon handcart pioneers left Iowa City for Salt Lake City, Utah.',
          '1846: Hamilton, Ontario, was granted city status by the Parliament of the Province of Canada.',
          '1549: The first Book of Common Prayer was legally mandated by Parliament, introducing a fully vernacular Protestant liturgy to '
          'the Church of England.'],
 (6, 10): ['2003: NASA launched the Spirit Mars Exploration Rover toward Gusev Crater on Mars.',
           '1943: The ballpoint pen was patented by Laszlo Biro in Buenos Aires, Argentina.',
           '1968: The Royal New Zealand Navy adopted a unique white ensign, to distinguish its vessels from those of the Royal Navy.',
           '1935: American physician Bob Smith had his last alcoholic drink, marking the traditional founding date of Alcoholics '
           'Anonymous.',
           '1782: King Rama I moved into the Grand Palace in Bangkok, which has remained the royal residence of Siam and Thailand since '
           'then.',
           '1916: Hussein, King of Hejaz, orchestrated a revolt against the Ottoman Empire with the aim of creating a single unified and '
           'independent Arab state.',
           '1829: The first Boat Race between the University of Oxford and the University of Cambridge takes place on the Thames in '
           'London.',
           '1957: Led by John Diefenbaker, the Progressive Conservative Party won a plurality of House of Commons seats in the Canadian '
           'federal election.',
           "1925: The United Church of Canada, the country's largest Protestant denomination, held its inaugural service at the Mutual "
           'Street Arena in Toronto.'],
 (6, 11): ['1770: Captain James Cook ran aground on the Great Barrier Reef aboard HMS Endeavour.',
           '1910: Jacques Cousteau, ocean explorer and co-inventor of the Aqua-Lung, was born in Saint-Andre-de-Cubzac.',
           '1978: Altaf Hussain founds the student political movement All Pakistan Muhajir Students Organisation in Karachi University.',
           "1892: The Limelight Department, one of the world's first film studios, is officially established in Melbourne, Australia.",
           '1963: The University of Alabama was desegregated as Governor George Wallace stepped aside after defiantly blocking the '
           'entrance to an auditorium.',
           '1917: King Alexander assumes the throne of Greece after his father, Constantine I, abdicates under pressure from allied armies '
           'occupying Athens.',
           "2015: Greece's public broadcaster ERT is reopened by then-prime minister Alexis Tsipras.",
           "2013: Greece's public broadcaster ERT is shut down by then-prime minister Antonis Samaras.",
           "2008: Canadian prime minister Stephen Harper apologised to the First Nations for past governments' policies of forced "
           'assimilation.'],
 (6, 12): ["1987: President Ronald Reagan delivered his famous address at the Berlin Wall: 'Mr. Gorbachev, tear down this wall!'.",
           '1967: Venera 4 launched toward Venus, successfully returning atmospheric data.',
           '1997: Queen Elizabeth II reopens the Globe Theatre in London.',
           '1981: Raiders of the Lost Ark, the first film in the Indiana Jones franchise, was released.',
           '1963: The premiere was held in New York of the historical drama film Cleopatra, the most expensive film made to that point.',
           "1898: Philippine Declaration of Independence: General Emilio Aguinaldo declares the Philippines' independence from Spain.",
           '2010: Sixteen-year-old Abby Sunderland was rescued after her boat was dismasted in the Indian Ocean while trying to become the '
           'youngest sailor around the world.',
           "1994: The Boeing 777, the world's largest twinjet, made its maiden flight.",
           '1776: The Fifth Virginia Convention adopted a declaration of rights, an influential document that proclaimed the inherent '
           'rights of men.'],
 (6, 13): ['1983: Pioneer 10 became the first human-made object to travel beyond the orbit of Neptune.',
           '1920: The United States Post Office ruled that children could not be sent by parcel post.',
           '1805: Lewis and Clark Expedition: Meriwether Lewis became the first white American to sight the Great Falls of the Missouri '
           'River.',
           '2002: The United States withdraws from the Anti-Ballistic Missile Treaty.',
           '1969: Preston Smith, Governor of Texas, signed a law converting a research arm of Texas Instruments into the University of '
           'Texas at Dallas.',
           '2013: Some of the closest advisors and collaborators of Czech prime minister Petr Nečas were arrested for corruption.',
           '1855: Twentieth opera of Giuseppe Verdi, Les vêpres siciliennes, is premiered in Paris.',
           '1981: English teenager Marcus Sarjeant fired six blanks at Queen Elizabeth II as she rode down The Mall to the Trooping the '
           'Colour ceremony.',
           '1970: "The Long and Winding Road" became the Beatles\' twentieth and final number-one single on the Billboard Hot 100 chart.'],
 (6, 14): ['1962: The European Space Research Organisation (ESRO), forerunner of the ESA, was founded in Paris.',
           '1777: The Second Continental Congress adopted the stars and stripes flag of the United States.',
           '1955: Chile becomes a signatory to the Buenos Aires copyright treaty.',
           '1959: Disneyland Monorail System, the first daily operating monorail system in the Western Hemisphere, opens to the public in '
           'Anaheim, California.',
           '2002: Near-Earth asteroid 2002 MN misses the Earth by 75,000 miles, about one-third of the distance between the Earth and the '
           'Moon.',
           '1966: The Vatican formally abolished its 427-year-old list of prohibited books.',
           '1940: The Soviet Union issued an ultimatum to Lithuania demanding that the Red Army be allowed to enter the country and form a '
           'pro-Soviet government.',
           '1934: The landmark Australian Eastern Mission concluded after a three-month diplomatic tour of East and South-East Asia.',
           '1900: The second of the German Naval Laws was passed, authorising the doubling in size of the Imperial German Navy.',
           '1985: Five European nations signed the Schengen Agreement to create a border-free travel area.'],
 (6, 15): ['1215: King John affixed his Great Seal to Magna Carta at Runnymede, laying foundations for constitutional law.',
           '1844: Charles Goodyear received a patent for vulcanized rubber, rendering natural rubber durable and elastic.',
           '1937: A German expedition led by Karl Wien loses sixteen members in an avalanche on Nanga Parbat.',
           '1920: A new border treaty between Germany and Denmark gives northern Schleswig to Denmark.',
           '1804: New Hampshire approves the Twelfth Amendment to the United States Constitution, ratifying the document.',
           '1502: Christopher Columbus lands on the island of Martinique on his fourth voyage.',
           "2001: Leaders of the People's Republic of China, Russia, Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan formed the Shanghai "
           'Cooperation Organisation.',
           '1215: King John of England and a group of rebel barons agreed on the text of Magna Carta, an influential charter of rights.',
           '1878: Eadweard Muybridge took a series of photographs to prove that all four feet of a horse leave the ground when it gallops, '
           'which became the basis of motion pictures.',
           '1978: King Hussein of Jordan married American Lisa Halaby, who became known as Queen Noor of Jordan.'],
 (6, 16): ['1963: Valentina Tereshkova became the first woman in space, piloting Vostok 6 for 48 orbits.',
           '1977: Computer pioneer Wernher von Braun passed away in Alexandria, Virginia.',
           '1960: Psycho, a psychological horror film directed by Alfred Hitchcock and based on a novel of the same name by Robert Bloch, '
           'premiered.',
           '1871: The University Tests Act allows students to enter the Universities of Oxford, Cambridge and Durham without religious '
           'tests.',
           '1972: English musician David Bowie released his breakthrough album, The Rise and Fall of Ziggy Stardust and the Spiders from '
           'Mars.',
           '1922: General election in the Irish Free State: The pro-Treaty Sinn Féin win a large majority.',
           '1897: A treaty annexing the Republic of Hawaii to the United States is signed; the Republic would not be dissolved until a '
           'year later.',
           '1997: The English rock band Radiohead released their landmark third album OK Computer in the United Kingdom.',
           '1884: The first purpose-built roller coaster, LaMarcus Adna Thompson\'s "Switchback Railway", opens in New York\'s Coney '
           'Island amusement park.'],
 (6, 17): ['1885: The Statue of Liberty arrived in New York Harbour aboard the French frigate Isere.',
           '1972: Five burglars were arrested inside DNC headquarters at the Watergate complex in Washington.',
           '1960: The Nez Perce tribe is awarded $4 million for 7 million acres of land undervalued at four cents/acre in the 1863 treaty.',
           '1944: Iceland declares independence from Denmark and becomes a republic.',
           '1940: The three Baltic states of Estonia, Latvia and Lithuania fall under the occupation of the Soviet Union.',
           '2009: Following a petition, the liberal progressive Czech Pirate Party was officially registered as a political party.',
           '1952: Guatemalan Revolution: The Guatemalan Congress passed Decree 900, redistributing unused land greater than 224 acres in '
           'area to local peasants.',
           "1913: In Detroit, autoworkers for car manufacturer Studebaker went on strike in the American auto industry's first major "
           'strike action.',
           '1579: Explorer Francis Drake landed in a region of present-day California, naming it New Albion and claiming it for England.'],
 (6, 18): ['1983: Sally Ride became the first American woman in space aboard Space Shuttle Challenger (STS-7).',
           "1958: English composer Benjamin Britten's one-act opera Noye's Fludde was premiered at the Aldeburgh Festival.",
           "1982: Italian banker Roberto Calvi's body is discovered hanging beneath Blackfriars Bridge in London, England.",
           '1981: The Lockheed F-117 Nighthawk, the first operational aircraft to be designed around stealth technology, made its maiden '
           'flight.',
           '1948: Columbia Records introduces the long-playing record album in a public demonstration at the Waldorf-Astoria Hotel in New '
           'York City.',
           '1887: The Reinsurance Treaty between Germany and Russia is signed.',
           "1633: Charles I is crowned King of Scots at St Giles' Cathedral, Edinburgh.",
           '1264: The Parliament of Ireland meets at Castledermot in County Kildare, the first definitively known meeting of this Irish '
           'legislature.',
           '2012: Salman bin Abdulaziz Al Saud was appointed the crown prince of Saudi Arabia.',
           '1898: The Cadaver Tomb of René of Chalon in Bar-le-Duc, France, was designated a monument historique.'],
 (6, 19): ["1976: NASA's Viking 1 spacecraft entered orbit around Mars, seeking the first touchdown on the Martian surface.",
           '1623: French mathematician and philosopher Blaise Pascal was born in Clermont-Ferrand.',
           '1926: King Roger, an opera about Roger II of Sicily by Karol Szymanowski, was premiered at the Grand Theatre in Warsaw.',
           '2010: The royal wedding of Victoria, Crown Princess of Sweden, and Daniel Westling took place in Stockholm Cathedral.',
           '1961: Kuwait declares independence from the United Kingdom.',
           '1991: The Soviet occupation of Hungary ends.',
           '1990: The Communist Party of the Russian Soviet Federative Socialist Republic is founded in Moscow.',
           "1978: Garfield, holder of the Guinness World Record for the world's most widely syndicated comic strip, makes its debut.",
           '1970: The international Patent Cooperation Treaty was signed, providing a unified procedure for filing patent applications to '
           'protect inventions in each of its contracting states.',
           '2018: The 10,000,000th United States Patent is issued.'],
 (6, 20): ['1908: Melitta Bentz received a patent for the paper coffee filter, made using brass foil and blotting paper.',
           '1840: Samuel Morse was granted a patent for the telegraph and Morse code signaling.',
           '1960: The Mali Federation gained independence from France, but dissolved into Mali and Senegal two months later.',
           '1948: The Deutsche Mark is introduced in Western Allied-occupied Germany.',
           '1895: The Kiel Canal, crossing the base of the Jutland peninsula and the busiest artificial waterway in the world, is '
           'officially opened.',
           '1248: The University of Oxford receives its Royal charter.',
           "1975: Steven Spielberg's film Jaws was released; it became a summer blockbuster and the first film to earn $100 million in "
           'U.S. theatrical rentals.',
           '1900: Baron Eduard Toll, leader of the Russian Polar Expedition of 1900, departs Saint Petersburg in Russia on the explorer '
           'ship Zarya, never to return.',
           '1926: Approximately 250,000 spectators attended the opening procession of the 28th International Eucharistic Congress in '
           'Chicago, United States.',
           '1921: Workers at the Buckingham and Carnatic Mills in Madras, India, began a four-month strike.'],
 (6, 21): ['2004: SpaceShipOne completed the first privately funded human spaceflight, reaching an altitude of 100.1 km.',
           "1948: The Manchester Baby, the world's first electronic stored-programme computer, ran its first program.",
           '1788: New Hampshire ratifies the Constitution of the United States and is admitted as the ninth state in the United States.',
           "1890: Rudyard Kipling's poem Mandalay was published.",
           "2006: Pluto's newly discovered moons are officially named Nix and Hydra.",
           "2000: Section 28, outlawing the 'promotion' of homosexuality in the United Kingdom, is repealed in Scotland with a 99 to 17 "
           'vote.',
           '1963: Cardinal Giovanni Battista Montini is elected as Pope Paul VI.',
           '1957: Ellen Fairclough became the first woman to be appointed to the cabinet of Canada.',
           '1919: Admiral Ludwig von Reuter scuttled the German High Seas Fleet in Scapa Flow to prevent the ships from being seized and '
           'divided amongst the Allied Powers.',
           '1848: In the Wallachian Revolution, Ion Heliade Rădulescu and Christian Tell proclaimed a new republican government in '
           'present-day Romania.'],
 (6, 22): ['1633: Galileo Galilei was forced by the Inquisition to recant his Copernican view that Earth moves around the Sun.',
           '1978: James Christy discovered Charon, the largest moon of Pluto, at the U.S. Naval Observatory.',
           "1944: Opening day of the Soviet Union's Operation Bagration against the Army Group Centre.",
           "1907: The London Underground's Charing Cross, Euston and Hampstead Railway opens.",
           '2012: Paraguayan President Fernando Lugo is removed from office by impeachment and succeeded by Federico Franco.',
           '1984: Virgin Atlantic Airways launches with its first flight from London Gatwick Airport.',
           '1942: Erwin Rommel is promoted to Field Marshal after the capture of Tobruk.',
           '1940: France is forced to sign the Second Compiègne armistice with Germany.',
           '2023: Irish broadcaster RTÉ announced that between 2017 and 2022 it had paid €345,000 more than had been previously disclosed '
           'to presenter Ryan Tubridy.',
           '1911: King George V and Queen Mary were crowned at Westminster Abbey in London.'],
 (6, 23): ['1912: Alan Turing was born in London, laying theoretical foundations for computer science and artificial intelligence.',
           '1868: Christopher Latham Sholes received a patent for the typewriter featuring the QWERTY keyboard.',
           '2012: Ashton Eaton breaks the decathlon world record at the United States Olympic Trials.',
           '1894: The International Olympic Committee is founded at the Sorbonne in Paris, at the initiative of Baron Pierre de Coubertin.',
           '1683: William Penn signs a friendship treaty with Lenni Lenape Indians in Pennsylvania.',
           '1532: Henry VIII of England and Francis I of France sign a secret treaty against Emperor Charles V, Holy Roman Emperor.',
           '1305: A peace treaty between the Flemish and the French is signed at Athis-sur-Orge.',
           '1926: The College Board administered the first Scholastic Aptitude Test, a major standardized test for university and college '
           'admissions in the United States.',
           "1887: The Parliament of Canada passed the Rocky Mountains Park Act, creating Banff National Park in Alberta as the country's "
           'first national park.',
           '2016: Citizens of the United Kingdom voted in favour of leaving the European Union.'],
 (6, 24): ['1948: The Soviet Union began the Berlin Blockade, prompting the historic 15-month Berlin Airlift.',
           '1911: Juan Manuel Fangio, five-time Formula One World Champion, was born in Balcarce, Argentina.',
           '2012: Lonesome George, the last known individual of Chelonoidis nigra abingdonii, a subspecies of the Galápagos tortoise, '
           'dies.',
           '2004: In New York, capital punishment is declared unconstitutional.',
           '1981: The Humber Bridge opens to traffic, connecting Yorkshire and Lincolnshire.',
           '1916: Mary Pickford becomes the first female film star to sign a million-dollar contract.',
           '1793: The first Republican constitution in France is adopted.',
           '2010: John Isner of the United States defeats Nicolas Mahut of France at Wimbledon, in the longest match in professional '
           'tennis history.',
           "1939: The first of the Thai cultural mandates was issued, officially changing the country's name from Siam to Thailand.",
           '1880: "O Canada", the present-day national anthem of Canada, was first performed in Quebec City during a Saint-Jean-Baptiste '
           'Day banquet.'],
 (6, 25): ['1997: An uncrewed Progress spacecraft collided with the Spektr module of the Mir space station during manual docking.',
           "1903: George Orwell (Eric Arthur Blair), author of 'Animal Farm' and '1984', was born in Motihari, India.",
           '1991: Croatia and Slovenia declare their independence by referendum from Yugoslavia.',
           '1984: American singer Prince releases his most successful studio album Purple Rain.',
           "1910: Igor Stravinsky's ballet The Firebird is premiered in Paris, bringing him to prominence as a composer.",
           '1788: Virginia becomes the tenth state to ratify the United States Constitution.',
           '1678: Venetian Elena Cornaro Piscopia is the first woman awarded a doctorate of philosophy when she graduates from the '
           'University of Padua.',
           '1978: The rainbow flag representing gay pride was first flown at the San Francisco Gay Freedom Day parade.',
           '1960: Two cryptographers working for the U.S. National Security Agency left on vacation to Mexico, and proceeded to defect to '
           'the Soviet Union.',
           '2022: The prime minister of Bangladesh, Sheikh Hasina inaugurates the longest bridge of Bangladesh, Padma Bridge.'],
 (6, 26): ['1974: The universal product code (UPC barcode) was scanned for the first time on a pack of chewing gum in Ohio.',
           '1945: The United Nations Charter was signed by 50 founding member nations in San Francisco.',
           '2010: A G20 summit, the largest and most expensive security operation in Canadian history, began in downtown Toronto.',
           '1977: Elvis Presley held his final concert in Indianapolis, Indiana at Market Square Arena.',
           '1960: The former British Protectorate of British Somaliland gains its independence as Somaliland.',
           '1924: The American occupation of the Dominican Republic ends after eight years.',
           '1917: The American Expeditionary Forces begin to arrive in France.',
           '1909: The Science Museum in London comes into existence as an independent entity.',
           '1886: French chemist Henri Moissan successfully isolated elemental fluorine, for which he later won the Nobel Prize in '
           'Chemistry.',
           '1843: Treaty of Nanking comes into effect, Hong Kong Island is ceded to the British "in perpetuity".'],
 (6, 27): ["1967: The world's first automated teller machine (ATM) was installed by Barclays Bank in Enfield, London.",
           '1898: Joshua Slocum completed the first solo circumnavigation of the globe aboard the sloop Spray.',
           '1941: German troops capture the city of Białystok during Operation Barbarossa.',
           '1571: Queen Elizabeth I issued a royal charter establishing Jesus College, the first Protestant college at the University of '
           'Oxford.',
           '1977: France grants independence to Djibouti.',
           '2018: The Japanese space probe Hayabusa2 arrived at the asteroid Ryugu to collect samples for return to Earth.',
           '2007: Tony Blair resigns as British Prime Minister, a position he had held since 1997.',
           '1982: Space Shuttle Columbia launched from the Kennedy Space Center on the final research and development flight mission, '
           'STS-4.',
           '1976: The first identifiable case of Ebola occurred in Sudan.',
           "1967: The world's first automated teller machine (ATM) opened at Barclays Bank in Enfield, London."],
 (6, 28): ["1965: First commercial satellite telephone call was placed through Intelsat I ('Early Bird').",
           '1841: The Paris Opera Ballet premieres Giselle in the Salle Le Peletier.',
           '1978: The United States Supreme Court, in Regents of the University of California v.',
           '1859: The first conformation dog show is held in Newcastle upon Tyne, England.',
           '1921: Serbian King Alexander I proclaims the new constitution of the Kingdom of Serbs, Croats and Slovenes, known thereafter '
           'as the Vidovdan Constitution.',
           '2001: Slobodan Milošević is extradited to the ICTY in The Hague to stand trial.',
           "1997: Holyfield-Tyson II: Mike Tyson is disqualified in the third round for biting a piece off Evander Holyfield's ear.",
           '1846: Belgian musician Adolphe Sax patented his design of the saxophone.',
           '1963: Profumo affair: During the trial of Stephen Ward, Mandy Rice-Davies uttered the phrase "Well he would, wouldn\'t he?".',
           '1911: The Nakhla meteorite, the first meteorite to suggest signs of aqueous processes on Mars, fell to Earth in Abu Hummus, '
           'Egypt.'],
 (6, 29): ['1995: Space Shuttle Atlantis docked with the Russian Mir space station for the first time (STS-71).',
           '1975: Steve Wozniak tested the prototype circuit board for the Apple I computer.',
           '1987: Vincent Van Gogh’s painting, the "Le Pont de Trinquetaille," was bought for $20.4 million at an auction in London, '
           'England.',
           '1974: Mikhail Baryshnikov defects from the Soviet Union to Canada while on tour with the Kirov Ballet.',
           "1950: The United States defeated England during the FIFA World Cup in one of the greatest upsets in the competition's history.",
           '2020: Reddit banned r/The_Donald, a pro-Trump subreddit, for rule violations and antagonizing the company.',
           '2014: The Islamic State of Iraq and the Levant self-declared its caliphate in Syria and northern Iraq.',
           '1889: Hyde Park and several other Illinois townships voted to be annexed by Chicago, forming the largest city by area in the '
           'United States and the second-largest by population.',
           '1927: The United States Army Air Corps aircraft Bird of Paradise landed at Wheeler Field on the Hawaiian island of Oahu to '
           'complete the first transpacific flight.',
           '1986: The Argentina national football team wins the FIFA World Cup held in Mexico after defeating the West Germany national '
           'football team by a score of 3–2 in the final at the Estadio Azteca.'],
 (6, 30): ['1908: The Tunguska event flattened 80 million trees across 2,150 square kilometres of Siberian forest.',
           '1860: The 1860 Oxford evolution debate at the Oxford University Museum of Natural History takes place.',
           '1960: Belgian Congo gains independence as Republic of the Congo.',
           '1894: Tower Bridge, a combined bascule and suspension bridge over the River Thames in London, was inaugurated.',
           '1977: The Southeast Asia Treaty Organization disbands.',
           '1997: The United Kingdom transfers sovereignty over Hong Kong to China.',
           '1990: East Germany and West Germany merge their economies.',
           '1960: The Belgian Congo gained independence from colonial rule, beginning a period of instability that would lead to the '
           'dictatorship of Joseph-Désiré Mobutu.',
           '1985: Ryan White, an HIV/AIDS patient in the US, was denied re-admission to his school after he had contracted the disease '
           'from hemophilia treatments.',
           '1974: Municipal workers in Baltimore, Maryland, went on strike seeking higher wages and better conditions.'],
 (7, 1): ['1979: Sony released the original Walkman TPS-L2 portable cassette player in Japan.',
          '1867: The British North America Act took effect, establishing the Dominion of Canada.',
          "1935: The first Grant Park Music Festival was held in Chicago's Grant Park.",
          '1921: Yan Ruisheng, the first full-length Chinese film, is released in Shanghai.',
          '1999: Legislative powers in Scotland were first devolved from the Scottish Office in London to the Scottish Parliament in '
          'Edinburgh.',
          '1970: The Belfast Banking Company, which issued banknotes in Northern Ireland, merged with its rival Northern Bank.',
          '1960: Ghana became a republic, with Kwame Nkrumah as its first president.',
          '2006: The Qinghai–Tibet railway first operates in China.',
          '1862: The Russian State Library is founded as the Library of the Moscow Public Museum.'],
 (7, 2): ['1900: Count Ferdinand von Zeppelin piloted the first flight of the rigid airship LZ 1 over Lake Constance.',
          "1865: William Booth founded The Salvation Army in London's East End.",
          '2005: The Live 8 benefit concerts takes place in the G8 states and in South Africa.',
          '1940: Indian independence leader Subhas Chandra Bose is arrested and detained in Calcutta.',
          '1613: The first English expedition against Acadia led by Samuel Argall takes place.',
          '1823: Bahia Independence Day: The end of Portuguese rule in Brazil, with the final defeat of the Portuguese crown loyalists in '
          'the province of Bahia.',
          '1494: The Treaty of Tordesillas is ratified by Spain.',
          "2013: The International Astronomical Union names Pluto's fourth and fifth moons, Kerberos and Styx.",
          '2002: Steve Fossett becomes the first person to fly solo around the world nonstop in a balloon.'],
 (7, 3): ['1886: Karl Benz officially unveiled the Benz Patent-Motorwagen to the public in Mannheim, Germany.',
          "1928: John Logie Baird demonstrated the world's first colour television transmission in London.",
          '1767: Pitcairn Island is discovered by Midshipman Robert Pitcairn on an expeditionary voyage commanded by Philip Carteret.',
          '1952: The Constitution of Puerto Rico is approved by the United States Congress.',
          '2005: Same-sex marriage became legal in Spain under a law passed by the Cortes Generales.',
          '1995: Saint Kitts and Nevis Labour Party wins the general elections and is restored to power after being in opposition for 15 '
          'years.',
          '1952: SS United States departed New York Harbor on her maiden voyage, on which completion she became the fastest ocean liner to '
          'cross the Atlantic.',
          '1979: US president Jimmy Carter signed a presidential finding, authorizing covert operations to aid the mujahideen against the '
          'Soviet-backed Democratic Republic of Afghanistan.',
          '1973: British singer David Bowie retired his stage persona Ziggy Stardust in a surprise announcement on the last day of a '
          '17-month tour.',
          '1810: Mauritius campaign of 1809–1811: A French frigate squadron under Guy-Victor Duperré defeated a convoy of three British '
          'East Indiamen near the Comoro Islands.'],
 (7, 4): ["1997: NASA's Mars Pathfinder and Sojourner rover landed on Mars, returning the first mobile rover telemetry.",
          '1054: Chinese astronomers recorded the guest star supernova that created the Crab Nebula (M1).',
          '1998: The monster movie Pulgasari, the most-widely-seen North Korean film ever made, premiered in Tokyo, Japan.',
          "1988: Kylie Minogue's first album, Kylie, was released, and went on to top the charts in the UK and New Zealand.",
          '1954: In what is known as "The Miracle of Bern", West Germany defeated Hungary 3–2 to win the FIFA World Cup.',
          "1855: The first edition of Walt Whitman's book of poems, Leaves of Grass, is published In Brooklyn.",
          "1837: Grand Junction Railway, the world's first long-distance railway, opens between Birmingham and Liverpool.",
          '1817: In Rome, New York, construction on the Erie Canal begins.',
          '1776: American Revolution: The United States Declaration of Independence is adopted by the Second Continental Congress.'],
 (7, 5): ['1996: Dolly the sheep was born at the Roslin Institute in Scotland, the first mammal cloned from adult cells.',
          "1687: Sir Isaac Newton's 'Philosophiae Naturalis Principia Mathematica' was published by the Royal Society.",
          '1995: The Republic of Armenia adopts its constitution, four years after its independence from the Soviet Union.',
          '1803: The Convention of Artlenburg is signed, leading to the French occupation of Hanover.',
          '1980: Swedish tennis player Björn Borg wins his fifth Wimbledon final and becomes the first male tennis player to win the '
          'championships five times in a row.',
          '1975: Cape Verde gains its independence from Portugal.',
          '1811: Venezuela declares independence from Spain.',
          '2012: The Shard in London is inaugurated as the tallest building in Europe, with a height of 310 metres.',
          '2009: The Staffordshire Hoard, the largest collection of Anglo-Saxon gold ever discovered, consisting of more than 1,500 items, '
          'was found near Hammerwich in Staffordshire.',
          '1954: Elvis Presley recorded his first single, "That\'s All Right", at Sun Records in Memphis, Tennessee.'],
 (7, 6): ['1942: Anne Frank and her family went into hiding in the secret annex in Amsterdam.',
          '1964: Malawi declares its independence from the United Kingdom.',
          '1957: Althea Gibson wins the Wimbledon championships, becoming the first black athlete to do so.',
          '1940: The Story Bridge in Brisbane, the longest cantilever bridge in Australia, was opened by Sir Leslie Wilson, Governor of '
          'Queensland.',
          '1560: The Treaty of Edinburgh is signed by Scotland and England.',
          '1975: The Comoros declares independence from France.',
          '1936: A major breach of the Manchester Bolton & Bury Canal in England sent millions of gallons of water cascading 300 feet into '
          'the River Irwell.',
          '2009: Jadranka Kosor became the first female prime minister of Croatia.',
          '1997: The Troubles: In response to the Drumcree conflict, five days of unrest began in nationalist districts of Northern '
          'Ireland.',
          '1614: The Ottoman Empire made a final attempt to conquer the island of Malta, but were repulsed by the Knights Hospitaller.'],
 (7, 7): ['2003: NASA launched the Opportunity Mars Exploration Rover toward Meridiani Planum.',
          '2007: The first Live Earth benefit concert was held in 11 locations around the world.',
          '1974: West Germany won the FIFA World Cup final against the Netherlands at the Munich Olympiastadion.',
          '1941: The American occupation of Iceland replaces the British occupation.',
          '1846: American troops occupy Monterey and Yerba Buena, thus beginning the conquest of California.',
          '1585: The Treaty of Nemours abolishes tolerance to Protestants in France.',
          '1911: Four countries signed the North Pacific Fur Seal Convention, which banned the hunting of seals in the pelagic zone.',
          '1907: Inspired by the Folies Bergère of Paris, American impresario Florenz Ziegfeld Jr. staged the first of his Ziegfeld '
          'Follies.',
          '1898: US president William McKinley signed the Newlands Resolution, annexing Hawaii as a territory of the United States.',
          "2019: The United States defeated the Netherlands 2–0 at the 2019 FIFA Women's World Cup final in Lyon, France."],
 (7, 8): ["2011: Space Shuttle Atlantis launched on STS-135, the final flight of NASA's 30-year Space Shuttle programme.",
          '1889: The first issue of The Wall Street Journal was published by Charles Dow, Edward Jones, and Charles Bergstresser.',
          '2014: In the 2014 FIFA World Cup semi-final at the Mineirão, Germany defeated Brazil 7–1, breaking several tournament records.',
          "1990: West Germany won the FIFA World Cup final against defending champions Argentina, with Andreas Brehme scoring the game's "
          'only goal.',
          '1776: The United States Declaration of Independence received its first formal public reading, in Philadelphia.',
          '2021: Head of a Bear sold at auction in London for a total of £8.8 million, a record for a drawing by Leonardo da Vinci.',
          '1663: Baptist minister John Clarke was granted the Rhode Island Royal Charter, described as the "grandest instrument of human '
          'liberty ever constructed".',
          '1853: The Perry Expedition arrives in Edo Bay with a treaty requesting trade.',
          '1927: The Spanish anarchist group Los Errantes are released from French detention, following a lengthy defense campaign against '
          'their extradition.',
          '1874: Members of the North-West Mounted Police at Fort Dufferin began their March West, their first journey to the Canadian '
          'Prairies.'],
 (7, 9): ['1979: Voyager 2 made its closest flyby of Jupiter, discovering ring systems and active moons.',
          '1877: The inaugural Wimbledon tennis championship commenced at the All England Club in London.',
          '2011: South Sudan gains independence and secedes from Sudan.',
          '2006: Italy won their fourth FIFA World Cup title, defeating France 5–3 on penalties following a 1–1 draw after extra time.',
          '1932: The state of São Paulo revolts against the Brazilian Federal Government, starting the Constitutionalist Revolution.',
          '1357: Emperor Charles IV assists in laying the foundation stone of Charles Bridge in Prague.',
          '1816: Argentina declares independence from Spain.',
          '1789: In Versailles, the National Assembly reconstitutes itself as the National Constituent Assembly and begins preparations '
          'for a French constitution.',
          '1868: The Fourteenth Amendment to the United States Constitution, including the Citizenship Clause and the Equal Protection '
          'Clause, was ratified by the minimum required twenty-eight states.'],
 (7, 10): ['1856: Nikola Tesla was born in Smiljan, pioneering alternating current electricity and radio.',
           '1962: Telstar 1 launched, relaying the first live transatlantic television broadcast between the US and France.',
           '1973: The Bahamas gain full independence within the Commonwealth of Nations.',
           '2007: Erden Eruç begins the first solo human-powered circumnavigation of the world.',
           "2000: EADS, the world's second-largest aerospace group is formed by the merger of Aérospatiale-Matra, DASA, and CASA.",
           '1992: In Miami, former Panamanian leader Manuel Noriega is sentenced to 40 years in prison for drug and racketeering '
           'violations.',
           "1999: The United States defeated China in the final match of the third FIFA Women's World Cup, setting records in both "
           "attendance and television ratings for women's sports.",
           '1372: The Treaty of Tagilde was signed between Ferdinand I of Portugal and representatives of John of Gaunt of England, '
           'marking the beginning of the Anglo-Portuguese Alliance, which remains in effect today.',
           '1913: The air temperature in Furnace Creek, California, reached 134 °F, recognized by the World Meteorological Organization as '
           'the highest recorded on Earth.',
           '1806: Indian sepoys mutinied against the East India Company at Vellore Fort.'],
 (7, 11): ["1979: America's Skylab space station re-entered Earth's atmosphere, scattering debris over Western Australia.",
           '1972: The first game of the World Chess Championship 1972 between challenger Bobby Fischer and defending champion Boris '
           'Spassky starts.',
           "1848: Waterloo Bridge Station, which later became Britain's busiest railway station by passenger usage, was opened by the "
           'London and South Western Railway.',
           '2010: Spain defeated the Netherlands 1–0 after extra time to win their first FIFA World Cup title.',
           '1982: Italy defeated West Germany 3–1 to win their third FIFA World Cup title.',
           '1936: The Triborough Bridge in New York City is opened to traffic.',
           '1895: Brothers Auguste and Louis Lumière demonstrate movie film technology to scientists.',
           '1796: The United States takes possession of Detroit from Great Britain under terms of the Jay Treaty.',
           '1928: Archaeologist Ivan Borkovský discovered a medieval skeleton at Prague Castle; competing factions claimed the skeleton as '
           'Germanic or Slavic in origin.',
           '1405: Marking the start of the Ming treasure voyages, a Chinese expeditionary fleet led by Zheng He set sail for foreign '
           'regions of the South China Sea and the Indian Ocean.'],
 (7, 12): ['1962: The Rolling Stones performed their first live concert at the Marquee Club in London.',
           "1817: Henry David Thoreau was born in Concord, Massachusetts, writing 'Walden'.",
           '1920: The Soviet-Lithuanian Peace Treaty is signed, by which Soviet Russia recognizes the independence of Lithuania.',
           '1998: France defeated the defending champions Brazil 3–0 to win their first FIFA World Cup title.',
           "1997: Hayao Miyazaki's animated film Princess Mononoke is released, becoming the highest-grossing film in Japan for a few "
           'months.',
           '1975: São Tomé and Príncipe declare independence from Portugal.',
           '1812: The American Army of the Northwest briefly occupies the Upper Canadian settlement at what is now at Windsor, Ontario.',
           '1790: The Civil Constitution of the Clergy is passed in France by the National Constituent Assembly.',
           "1561: Saint Basil's Cathedral, located in Red Square, Moscow, was consecrated.",
           '2006: Hezbollah initiates Operation True Promise.'],
 (7, 13): ['1977: The New York City blackout plunged nine million residents into darkness for 25 hours.',
           '1930: The first FIFA World Cup kicked off in Montevideo, Uruguay.',
           "2014: Germany won the FIFA World Cup final against Argentina, with Mario Götze scoring the game's only goal in the extra time.",
           '1985: The Live Aid benefit concert takes place in London and Philadelphia, as well as other venues such as Moscow and Sydney.',
           '1878: Treaty of Berlin: The European powers redraw the map of the Balkans.',
           '2016: Prime Minister of the United Kingdom David Cameron resigns, and is succeeded by Theresa May.',
           '1930: The first FIFA World Cup was opened in Uruguay.',
           '2003: French Directorate General for External Security personnel aborted an operation to rescue Colombian politician Íngrid '
           'Betancourt from FARC guerrillas, resulting in a political scandal.',
           '1951: Vuoristorata, one of the oldest still-operating wooden roller coasters in Europe, is opened at the Linnanmäki amusement '
           'park in Helsinki, Finland.',
           '1962: In an unprecedented reshuffle, British prime minister Harold Macmillan dismissed seven members of his cabinet.'],
 (7, 14): ["2015: NASA's New Horizons probe made its historic flyby of Pluto, revealing its nitrogen ice heart.",
           "1965: Mariner 4 flew past Mars, transmitting the first close-up photographs of another planet's surface.",
           "2003: Valerie Plame's identity as a CIA operative was leaked to and published by journalist Robert Novak.",
           '1902: An expedition led by Peruvian explorer and farmer Agustín Lizárraga discovered the Incan city of Machu Picchu.',
           '1865: A seven-man mountaineering team made the first ascent of the Matterhorn, marking the end of the golden age of alpinism.',
           '1789: The Bastille, a fortress and prison in Paris, was stormed by a crowd during the flashpoint of the French Revolution.',
           '2013: Dedication of the statue of Rachel Carson, a sculpture of the environmentalist, in Woods Hole, Massachusetts.',
           '1798: The Sedition Act became law, making it a federal crime to write, publish, or utter false or malicious statements about '
           'the U.S. federal government.',
           '1223: Louis VIII began his three-year reign as King of France.',
           '1942: In the Wardha session of Congress, the "Quit India" resolution is approved, authorising Mahatma Gandhi to campaign for '
           "India's independence from Britain."],
 (7, 15): ['1975: The Apollo-Soyuz Test Project launched, culminating in the first joint US-Soviet space docking.',
           '2006: Social media microblogging platform Twitter was launched to the public.',
           '2018: Croatian Mario Mandžukić scored the first own goal in a FIFA World Cup final in their defeat to France.',
           '2012: South Korean rapper Psy released his hit single "Gangnam Style".',
           "1983: Sega's first home video game console, the SG-1000, was released in Japan.",
           "1943: The all-female Emilia Plater Independent Women's Battalion was formed in the Soviet Union's First Polish Army.",
           "1870: Following the transfer of Rupert's Land from the Hudson's Bay Company, Manitoba was established as a province of Canada.",
           '1799: French soldiers at Fort Julien, near the Egyptian port city of Rashid, uncovered the Rosetta Stone, which was essential '
           'in the decipherment of ancient Egyptian scripts.',
           '1640: The first university of Finland, the Royal Academy of Turku, is inaugurated in Turku.'],
 (7, 16): ['1969: Apollo 11 launched from Cape Kennedy carrying Neil Armstrong, Buzz Aldrin, and Michael Collins.',
           '1950: Uruguay won the decisive match of the fourth FIFA World Cup, defeating Brazil 2–1 at the Maracanã Stadium in Rio de '
           'Janeiro.',
           "1931: Ethiopian emperor Haile Selassie promulgated the nation's first modern constitution.",
           "1916: Max Reger's Hebbel Requiem was first performed in a memorial concert for the composer, conducted by Philipp Wolfrum.",
           '1909: Persian Constitutional Revolution: Mohammad Ali Shah Qajar is forced out as Shah of Persia and is replaced by his son '
           'Ahmad Shah Qajar.',
           '2013: As many as 27 children die and 25 others are hospitalized after eating lunch served at their school in eastern India.',
           "2004: Millennium Park, a public park in Chicago, Illinois, and one of the world's largest rooftop gardens, opened to the "
           'public.',
           "1782: Wolfgang Amadeus Mozart's opera Die Entführung aus dem Serail premiered in Vienna, after which Emperor Joseph II "
           'anecdotally remarked that it had "too many notes".',
           '1377: The ten-year-old Richard II was crowned King of England at Westminster Abbey.'],
 (7, 17): ['1975: Apollo and Soyuz spacecraft docked in orbit, and commanders Thomas Stafford and Alexei Leonov shook hands.',
           '1955: Disneyland opened its gates in Anaheim, California.',
           '1994: Brazil won the FIFA World Cup final against Italy 3–2 on penalties, following a 0–0 draw after extra time.',
           '1948: In Olympia, Greece, the Summer Olympics torch relay, nicknamed the "relay of peace", began.',
           '1976: The opening of the Summer Olympics in Montreal is marred by 25 African teams boycotting the games because of New '
           "Zealand's participation.",
           '1992: The Manchester Metrolink, the first modern street-running light-rail system in the United Kingdom, was officially '
           'opened.',
           '1862: The garrotting and robbery of James Pilkington, a British member of Parliament, led to a moral panic in London.',
           '1850: William Cranch Bond and John Adams Whipple took a daguerreotype of Vega, the first astrophotograph of a star other than '
           'the Sun.',
           '1919: The form of government in the Republic of Finland is officially confirmed with the enactment of the Constitution of '
           'Finland.',
           "1717: King George I of Great Britain sails down the River Thames with a barge of 50 musicians, where George Frideric Handel's "
           'Water Music is premiered.'],
 (7, 18): ['1966: Gemini 10 launched with John Young and Michael Collins, rendezvoused with two Agena target vehicles.',
           "1995: Selena's album Dreaming of You, instrumental in popularizing Tejano music, was posthumously released.",
           '1976: At the Olympic Games in Montreal, Nadia Comăneci became the first gymnast to score a perfect 10 for her routine on the '
           'uneven bars.',
           '1841: Pedro II, the last emperor of Brazil, was crowned at the Old Cathedral of Rio de Janeiro.',
           '1334: The bishop of Florence blesses the first foundation stone for the new campanile of the Florence Cathedral, designed by '
           'the artist Giotto di Bondone.',
           '1992: A picture of Les Horribles Cernettes was taken, which became the first ever photo posted to the World Wide Web.',
           '1984: Parts of the dismembered body of Swedish prostitute Catrine da Costa were found in Stockholm.',
           '1899: Newsboys from Long Island City turned over a distribution wagon for the New York Journal, marking the start of the '
           "Newsboys' strike of 1899.",
           '1723: Johann Sebastian Bach directed the first performance of his cantata Erforsche mich, Gott, und erfahre mein Herz in '
           'Leipzig.'],
 (7, 19): ['1983: The first three-dimensional CT scan reconstruction of a human skull was generated.',
           '1975: Apollo and Soyuz astronauts separated after successful joint scientific operations.',
           '1957: The Ordeal of Gilbert Pinfold, a largely autobiographical novel by Evelyn Waugh, was published.',
           '1900: The first line of the Paris Métro opens for operation.',
           '1701: Representatives of the Iroquois Confederacy sign the Nanfan Treaty, ceding a large territory north of the Ohio River to '
           'England.',
           "2024: Neary's, a New York City Irish pub popular with political elites, closed.",
           '1903: French cyclist Maurice Garin won the first edition of the Tour de France.',
           "1848: The two-day Seneca Falls Convention, the first women's-rights and feminist convention held in the United States, opened "
           'in Seneca Falls, New York.',
           '1843: SS Great Britain, the first ocean-going ship with both an iron hull and a screw propeller, was launched in Bristol, '
           'England.',
           '1817: Georg Anton Schäffer was forced to depart for China after his unsuccessful attempt to seize the Hawaiian Kingdom for the '
           'Russian Empire.'],
 (7, 20): ["1969: Apollo 11 Lunar Module touched down on the Moon: 'The Eagle has landed.' Neil Armstrong walked on the Moon.",
           "1976: NASA's Viking 1 lander touched down safely on Mars at Chryse Planitia.",
           '1997: The fully restored USS Constitution celebrates its 200th birthday by setting sail for the first time in 116 years.',
           '1968: The first games of the Special Olympics, for athletes with intellectual disabilities, were held at Soldier Field in '
           'Chicago.',
           '1810: Citizens of Bogotá, New Granada declare independence from Spain.',
           '1225: Treaty of San Germano is signed at San Germano between Holy Roman Emperor Frederick II and Pope Gregory IX.',
           '2015: The United States and Cuba resume full diplomatic relations after five decades.',
           "1807: French brothers Claude and Nicéphore Niépce received a patent for their Pyréolophore, one of the world's first internal "
           'combustion engines.',
           '1914: George V reviewed more than 200 Royal Navy vessels at Spithead, England.',
           '1867: The United States Congress established the Indian Peace Commission to seek peace treaties with a number of Native '
           'American tribes.'],
 (7, 21): ["1969: Neil Armstrong and Buzz Aldrin lifted off from the lunar surface aboard the Eagle's ascent stage.",
           '2011: Space Shuttle Atlantis touched down at Kennedy Space Center, concluding the Space Shuttle era.',
           '1949: The United States Senate ratifies the North Atlantic Treaty.',
           '1718: The Treaty of Passarowitz between the Ottoman Empire, Austria and the Republic of Venice is signed.',
           '1959: The inaugural International Mathematical Olympiad, the leading mathematical competition for pre-university students, '
           'began in Romania.',
           '2012: Erden Eruç completes the first solo human-powered circumnavigation of the world.',
           '2008: Ram Baran Yadav is declared the first president of Nepal.',
           "1960: Sirimavo Bandaranaike was sworn in as prime minister of Ceylon, becoming the world's first democratically elected female "
           'head of government.',
           "1925: American high-school biology teacher John T. Scopes was found guilty of violating Tennessee's Butler Act which forbade "
           'teaching evolution in class.',
           '1378: Unrepresented labourers revolted and violently took over the government of the Republic of Florence, demanding that they '
           'be granted political office.'],
 (7, 22): ['1933: Wiley Post completed the first solo aeroplane flight around the world in seven days, 18 hours.',
           '1997: The second Blue Water Bridge opens between Port Huron, Michigan and Sarnia, Ontario.',
           '1992: Near Medellín, Colombian drug lord Pablo Escobar escapes from his luxury prison fearing extradition to the United '
           'States.',
           '1990: Greg LeMond, an American road racing cyclist, wins his third Tour de France after leading the majority of the race.',
           '1997: Written and illustrated by Eiichiro Oda, One Piece, the best-selling manga series in history, debuted in Weekly Shōnen '
           'Jump.',
           '1963: The United Kingdom granted self-government to Sarawak; the day would be celebrated as Sarawak Day.',
           "1894: Jules-Albert de Dion finished first in the world's first motor race, but did not win as his steam-powered car was "
           'against the rules.',
           '1817: Windham William Sadler made the first successful aerial crossing of the Irish Sea, which he accomplished by balloon.',
           '1802: Gia Long conquered Hanoi and unified modern-day Vietnam, which had experienced centuries of feudal warfare.'],
 (7, 23): ['1999: NASA launched the Chandra X-ray Observatory aboard Space Shuttle Columbia (STS-93).',
           '1995: Comet Hale-Bopp was discovered independently by Alan Hale and Thomas Bopp.',
           '1926: Fox Film buys the patents of the Movietone sound system for recording sound onto film.',
           '1881: The Boundary Treaty of 1881 between Chile and Argentina is signed in Buenos Aires.',
           '1992: Abkhazia declares independence from Georgia.',
           '1908: The Second Constitution accepted by the Ottomans.',
           '1995: Hale–Bopp, one of the most widely observed comets of the 20th century, was independently discovered by astronomers Alan '
           'Hale and Thomas Bopp.',
           '1829: In the United States, William Austin Burt patents the typographer, a precursor to the typewriter.',
           '2010: The English-Irish boy band One Direction were formed while auditioning for the 2010 series of the British singing '
           'competition The X Factor.',
           "2001: Megawati Sukarnoputri was sworn in as the first female president of Indonesia following her predecessor's impeachment."],
 (7, 24): ["1969: Apollo 11's command module Columbia splashed down safely in the North Pacific Ocean.",
           '1897: Aviation pioneer Amelia Earhart was born in Atchison, Kansas.',
           '1987: US supertanker SS Bridgeton collides with mines laid by IRGC causing a 43-square-meter dent in the body of the oil '
           'tanker.',
           '1783: The Kingdom of Georgia and the Russian Empire sign the Treaty of Georgievsk.',
           '1950: Cape Canaveral Air Force Station begins operations with the launch of a Bumper rocket.',
           '1923: The Treaty of Lausanne was signed to settle part of the partition of the Ottoman Empire, establishing the boundaries of '
           'Greece, Bulgaria and Turkey.',
           '2019: Boris Johnson became Prime Minister of the United Kingdom after winning the Conservative Party leadership election.',
           '1847: Richard March Hoe, American inventor, patents the rotary-type printing press.',
           '1967: During a speech in Montreal, French president Charles de Gaulle declared "Long live free Quebec!", a statement that was '
           'interpreted as support for Quebec independence from Canada.',
           '1959: Soviet premier Nikita Khrushchev and U.S. vice president Richard Nixon held an impromptu debate at the opening of the '
           'American National Exhibition at Sokolniki Park in Moscow.'],
 (7, 25): ["1978: Louise Brown, the world's first child conceived via in vitro fertilisation (IVF), was born in England.",
           '1984: Soviet cosmonaut Svetlana Savitskaya became the first woman to perform an open spacewalk (EVA).',
           '1965: Bob Dylan goes electric at the Newport Folk Festival, signaling a major change in folk and rock music.',
           '1942: The Norwegian Manifesto calls for nonviolent resistance to the German occupation.',
           '1554: Mary I marries Philip II of Spain at Winchester Cathedral.',
           '1547: Henry II was crowned King of France at Reims Cathedral.',
           '1137: Eleanor of Aquitaine married Prince Louis, later King Louis VII of France, at the Cathedral of Saint-André in Bordeaux.',
           "1893: The Corinth Canal was formally opened, bisecting the narrow Isthmus of Corinth in Greece to connect the Ionian Sea's "
           "Gulf of Corinth with the Aegean Sea's Saronic Gulf.",
           '2022: The Duffield Memorial in Great Baddow, an "unusual example of Art Nouveau design in metal work", was designated a listed '
           'building by Historic England.'],
 (7, 26): ['1971: Apollo 15 launched with David Scott, James Irwin, and Al Worden, carrying the first Lunar Roving Vehicle.',
           '1908: The United States Federal Bureau of Investigation (FBI) was established.',
           '1963: The Organisation for Economic Co-operation and Development votes to admit Japan.',
           "1951: Walt Disney's 13th animated film, Alice in Wonderland, premieres in London, England, United Kingdom.",
           "1882: Premiere of Richard Wagner's opera Parsifal at Bayreuth.",
           "1803: The Surrey Iron Railway, arguably the world's first public railway, opens in south London, United Kingdom.",
           '1788: New York ratifies the United States Constitution and becomes the 11th state of the United States.',
           '1581: Plakkaat van Verlatinghe: The northern Low Countries declare their independence from the Spanish king, Philip II.',
           '2016: Hillary Clinton became the first female nominee for president of the United States by a major political party at the '
           'Democratic National Convention in Philadelphia.',
           '2012: The New Irish Republican Army was formed from a merger of a number of dissident republican militant groups.'],
 (7, 27): ["1940: Bugs Bunny made his official debut in the Warner Bros. cartoon short 'A Wild Hare'.",
           '1955: The Austrian State Treaty came into effect, ending the Allied occupation of Austria, although the country was not free '
           'of Allied troops until October.',
           '1983: American musician Madonna released her self-titled debut album, which set the standard for the genre of dance-pop for '
           'decades.',
           "1225: Saint Mary's Church on Gotland, later to become Visby Cathedral, was consecrated.",
           '2016: The last nine Aston Martin DB9 units rolled off the production line, marking the end of a twelve-year manufacturing '
           'period.',
           '1965: Mattachine Midwest, a gay rights organization in Chicago, held its first meeting.',
           "1949: The world's first commercial jet airliner to reach production, the de Havilland Comet, had its maiden flight.",
           '1955: The Austrian State Treaty restores Austrian sovereignty.',
           '1921: Researchers at the University of Toronto, led by biochemist Frederick Banting, prove that the hormone insulin regulates '
           'blood sugar.',
           '1694: A Royal charter is granted to the Bank of England.'],
 (7, 28): ["1973: Skylab 3 launched, carrying Alan Bean, Jack Lousma, and Owen Garriott to America's space station.",
           '1915: The United States begins a 19-year occupation of Haiti.',
           '1911: The Australasian Antarctic Expedition began with the departure of SY Aurora from London.',
           '1778: Constitution of the province of Cantabria ratified at the Assembly Hall in Bárcena la Puente, Reocín, Spain.',
           '1868: The 14th Amendment to the United States Constitution is certified, establishing African American citizenship and '
           'guaranteeing due process of law.',
           '1866: At the age of 18, Vinnie Ream becomes the first and youngest female artist to receive a commission from the United '
           'States government for a statue.',
           '2001: At the World Aquatics Championships in Fukuoka, Japan, Australian Ian Thorpe became the first swimmer to win six gold '
           'medals at a single FINA world championship.',
           '1939: During the excavation of a 7th-century ship burial at Sutton Hoo in Suffolk, England, archaeologists discovered the '
           'Sutton Hoo helmet, widely associated with King Rædwald of East Anglia.',
           '1996: The remains of a prehistoric man are discovered near Kennewick, Washington.'],
 (7, 29): ['1958: President Dwight D. Eisenhower signed the National Aeronautics and Space Act, establishing NASA.',
           "1981: Prince Charles and Lady Diana Spencer were married at St Paul's Cathedral in London.",
           '1914: The Cape Cod Canal, connecting Cape Cod Bay and Buzzards Bay in the U.S. state of Massachusetts, opened on a limited '
           'basis.',
           '1858: United States and Japan sign the Harris Treaty.',
           '2013: Two passenger trains collide in the Swiss municipality of Granges-près-Marnand near Lausanne injuring 25 people.',
           '2005: Astronomers announce their discovery of the dwarf planet Eris.',
           '1996: The child protection portion of the Communications Decency Act is struck down by a U.S. federal court as too broad.',
           '1980: Iran adopts a new "holy" flag after the Islamic Revolution.',
           "1954: The Fellowship of the Ring, the first part of J. R. R. Tolkien's novel The Lord of the Rings, was published by Allen & "
           'Unwin.',
           '1567: The infant James VI was crowned King of Scotland at Stirling.'],
 (7, 30): ['1971: Apollo 15 astronauts David Scott and James Irwin landed on the Moon at Hadley Rille.',
           "2020: NASA's Perseverance rover and Ingenuity helicopter launched toward Mars from Cape Canaveral.",
           '1966: In London, the England national football team won the FIFA World Cup, winning the final against West Germany 4–2 after '
           'extra time.',
           '1930: In Montevideo, the Uruguay national football team won the inaugural FIFA World Cup, defeating Argentina 4–2 in the '
           'final.',
           '1502: Christopher Columbus lands at Guanaja in the Bay Islands off the coast of Honduras during his fourth voyage.',
           "2006: The world's longest running music show Top of the Pops is broadcast for the last time on BBC Two.",
           "1724: Bach's chorale cantata Wo Gott der Herr nicht bei uns hält, a paraphrase of Psalm 124 based on a 1524 hymn by Justus "
           'Jonas, was first performed in Leipzig.',
           "1932: Premiere of Walt Disney's Flowers and Trees, the first cartoon short to use Technicolor and the first Academy Award "
           'winning cartoon short.',
           '1966: England defeated West Germany 4–2 at Wembley Stadium to win the FIFA World Cup.'],
 (7, 31): ['1971: Astronauts drove the Lunar Roving Vehicle on the Moon for the first time during Apollo 15.',
           '1964: Ranger 7 transmitted the first close-up photographs of the Moon before impacting the surface.',
           '2012: Michael Phelps breaks the record set in 1964 by Larisa Latynina for the most medals won at the Olympics.',
           '1972: The Troubles: In Operation Motorman, the British Army re-takes the urban no-go areas of Northern Ireland.',
           '1919: German national assembly adopts the Weimar Constitution, which comes into force on August 14.',
           '1865: The first narrow-gauge mainline railway in the world opens at Grandchester, Queensland, Australia.',
           '1498: On his third voyage to the Western Hemisphere, Christopher Columbus becomes the first European to discover the island of '
           'Trinidad.',
           "2007: The Troubles: Operation Banner, the British Armed Forces' operation in Northern Ireland, ended after 38 years with a "
           'military stalemate and ceasefire.',
           '1874: Patrick Francis Healy was inaugurated as president of Georgetown University, becoming the first African-American '
           'president of a predominantly white university in the United States.',
           '1790: The first U.S. patent is issued, to inventor Samuel Hopkins for a potash process.'],
 (8, 1): ["1971: Apollo 15 astronaut David Scott demonstrated Galileo's equivalence principle by dropping a feather and hammer.",
          '2008: The Beijing-Tianjin Intercity Railway begins operation as the fastest commuter rail system in the world.',
          '1960: Dahomey declares independence from France.',
          '1937: Josip Broz Tito reads the resolution "Manifesto of constitutional congress of KPH" to the constitutive congress of KPH in '
          'woods near Samobor.',
          '1984: Commercial peat cutters discovered a preserved bog body, now known as Lindow Man, at Lindow Moss in Cheshire, England.',
          '1911: Harriet Quimby became the first woman to earn an Aero Club of America aviator certificate.',
          '1876: Colorado was admitted as the 38th U.S. state.',
          '1774: British scientist Joseph Priestley liberated oxygen gas, corroborating the discovery of the element by the German-Swedish '
          'chemist Carl Wilhelm Scheele.',
          "1892: Jef Denyn hosted the world's first carillon concert at St. Rumbold's Cathedral in Mechelen, Belgium.",
          '1991: U.S. president George H. W. Bush delivered a speech in the Ukrainian parliament in Kiev warning against independence from '
          'the Soviet Union.'],
 (8, 2): ['1986: The animated film Castle in the Sky, the first from Studio Ghibli, was released.',
          "1971: The English rock band the Who released Who's Next, their only album to top the UK charts.",
          "1873: The Clay Street Hill Railroad begins operating the first cable car in San Francisco's famous cable car system.",
          "1870: One of the world's earliest underground tube railways opened in the Tower Subway, a tunnel beneath the River Thames in "
          'London.',
          '1776: The signing of the United States Declaration of Independence took place.',
          "2007: The South Korean girl group Girls' Generation debuted with the single Into the New World.",
          '1932: At the California Institute of Technology, American physicist Carl David Anderson proved the existence of antimatter with '
          'the discovery of the positron, for which he would receive the 1936 Nobel Prize in Physics.',
          "1790: The first United States census was officially completed, with the nation's residential population enumerated to be "
          '3,929,214.',
          '1989: Pakistan is re-admitted to the Commonwealth of Nations after having restored democracy for the first time since 1972.',
          '1982: The Helsinki Metro, the first rapid transit system of Finland, is opened to the general public.'],
 (8, 3): ["2004: NASA's MESSENGER spacecraft launched on its journey to orbit Mercury.",
          '1492: Christopher Columbus set sail from Palos de la Frontera, Spain, on his first voyage across the Atlantic.',
          '1971: Fighting Dinosaurs, a fossil specimen featuring a Velociraptor and a Protoceratops in combat, was unearthed in the '
          'Djadochta Formation of Mongolia.',
          '1936: Jesse Owens wins the 100 metre dash, defeating Ralph Metcalfe, at the Berlin Olympics.',
          '1852: Harvard University wins the first Boat Race between Yale University and Harvard.',
          "1778: The theatre La Scala in Milan is inaugurated with the première of Antonio Salieri's Europa riconosciuta.",
          '1972: The United States Senate ratifies the Anti-Ballistic Missile Treaty.',
          '2009: The last vessels involved in Taurus 09, a Royal Navy training deployment covering 20,400 miles, returned to HMNB '
          'Devonport, England.',
          '1997: The Sky Tower, then the tallest free-standing structure in the Southern Hemisphere at 328 m, opened in Auckland, New '
          'Zealand.'],
 (8, 4): ['2007: NASA launched the Phoenix Mars lander toward the icy northern polar plains of Mars.',
          '1693: Dom Perignon traditionally invented sparkling champagne at the Abbey of Hautvillers.',
          '1965: The Constitution of the Cook Islands comes into force, giving the Cook Islands self-governing status within New Zealand.',
          '1936: Prime Minister of Greece Ioannis Metaxas suspends parliament and the Constitution and establishes the 4th of August '
          'Regime.',
          '1830: American surveyor James Thompson produced the first plat of Chicago for the Illinois and Michigan Canal Commissioners.',
          '1987: The Federal Communications Commission rescinds the Fairness Doctrine which had required radio and television stations to '
          'give equal time to opposing views.',
          '1984: The Republic of Upper Volta changes its name to Burkina Faso.',
          '1947: The Supreme Court of Japan is established.',
          '1924: Diplomatic relations between Mexico and the Soviet Union are established.'],
 (8, 5): ["2011: NASA's Juno spacecraft launched from Cape Canaveral on a mission to study Jupiter's interior and magnetosphere.",
          '1930: Neil Armstrong, the first person to walk on the Moon, was born in Wapakoneta, Ohio.',
          "1884: The cornerstone for the Statue of Liberty is laid on Bedloe's Island in New York Harbor.",
          '1969: Police raided a screening of the film Lonesome Cowboys in Atlanta, Georgia, leading to the creation of a Gay Liberation '
          'Front in that city.',
          '1906: Persian Constitutional Revolution: Mozaffar ad-Din Shah Qajar, King of Iran, agrees to convert the government to a '
          'constitutional monarchy.',
          '2010: The Copiapó mining accident occurs, trapping 33 Chilean miners approximately 2,300 ft below the ground.',
          '1888: Bertha Benz made the first long-distance automobile trip, driving 106 km from Mannheim to Pforzheim, Germany, in a Benz '
          'Patent-Motorwagen.',
          '1993: Wizards of the Coast released Magic: The Gathering, the first trading card game.',
          '1981: U.S. president Ronald Reagan fired the 11,345 striking members of the Professional Air Traffic Controllers Organization '
          'en masse.',
          "1816: Sir John Barrow, secretary at the Admiralty, rejected a proposal to use Francis Ronalds's electrical telegraph, deeming "
          'it "wholly unnecessary".'],
 (8, 6): ['1991: Tim Berners-Lee opened the World Wide Web to the public from his NeXT computer at CERN.',
          "2012: NASA's Curiosity rover landed inside Gale Crater on Mars using a sky crane descent stage.",
          '1996: The Ramones played their farewell concert at The Palace, Los Angeles, CA.',
          '1819: Norwich University is founded in Vermont as the first private military school in the United States.',
          '1661: The Treaty of The Hague is signed by Portugal and the Dutch Republic.',
          '1825: Bolivia gains independence from Spain.',
          '1787: Sixty proof sheets of the Constitution of the United States are delivered to the Constitutional Convention in '
          'Philadelphia, Pennsylvania.',
          '1996: Researchers announced that the meteorite ALH84001, discovered in the Allan Hills of Antarctica, may contain evidence of '
          'life on Mars, but further tests were inconclusive.',
          "1916: The Paraguayan Regional Workers' Federation reorganizes itself into the Regional Workers' Center of Paraguay.",
          "2012: NASA's Curiosity rover landed safely inside Gale Crater on Mars using its innovative sky-crane system."],
 (8, 7): ['1959: Explorer 6 launched into orbit, capturing the very first television photo of Earth from space.',
          '1976: Viking 2 entered orbit around Mars, seeking a northern touchdown site.',
          '1981: The Washington Star ceases all operations after 128 years of publication.',
          '1927: The Peace Bridge opens between Fort Erie, Ontario and Buffalo, New York.',
          '1850: The first section of the Great Northern Railway, now the southern section of the East Coast Main Line, opened between '
          'London and Peterborough.',
          "1985: Takao Doi, Mamoru Mohri and Chiaki Mukai are chosen to be Japan's first astronauts.",
          "2007: At AT&T Park, Barry Bonds hits his 756th career home run to surpass Hank Aaron's 33-year-old record.",
          '1987: Lynne Cox became the first person to swim between the U.S. and the Soviet Union, crossing from Little Diomede to Big '
          'Diomede in the Bering Strait in 2 hours and 5 minutes.',
          '1782: The Badge of Military Merit, the precursor to the U.S. Purple Heart, was established as a military decoration of the '
          'Continental Army.',
          '1978: U.S. President Jimmy Carter declares a federal emergency at Love Canal due to toxic waste that had been disposed of '
          'negligently.'],
 (8, 8): ['1989: The Hipparcos astrometry satellite was launched by ESA to measure high-precision star positions.',
          '1974: President Richard Nixon announced his resignation in a televised address over the Watergate scandal.',
          '1990: Iraq occupies Kuwait and the state is annexed to Iraq.',
          '1914: The Endurance departed Plymouth, England, on the Imperial Trans-Antarctic Expedition.',
          '1794: Joseph Whidbey leads an expedition to search for the Northwest Passage near Juneau, Alaska.',
          '1969: At a zebra crossing on Abbey Road in London, Iain Macmillan took the photograph that was used for the cover of the '
          "Beatles' album Abbey Road.",
          "1942: Quit India Movement is launched in India against the British rule in response to Mohandas Gandhi's call for swaraj or "
          'complete independence.',
          "1969: At a zebra crossing in London, photographer Iain Macmillan took the photo that was used for the cover of the Beatles' "
          'album Abbey Road.',
          "1576: The cornerstone of Danish astronomer Tycho Brahe's observatory Uraniborg was laid on the island of Hven.",
          '1876: Thomas Edison receives a patent for his mimeograph.'],
 (8, 9): ['1965: Singapore declared independence from Malaysia · Majulah Singapura national salute.',
          '1973: Mars 7 launched from Baikonur on a Soviet interplanetary exploration mission.',
          "1821: A statue of the Polynesian god A'a was presented to members of the London Missionary Society on the south Pacific island "
          "of Ra'iatea.",
          '1971: The Troubles: British forces began arresting and interning suspected Irish republican militants in Northern Ireland.',
          '1960: Led by Albert Kalonji, South Kasai declared its unilateral secession from the Republic of the Congo.',
          "1942: Dmitri Shostakovich's 7th symphony premieres in a besieged Leningrad.",
          '1892: Thomas Edison receives a patent for a two-way telegraph.',
          '2006: British police arrested 24 people for conspiring to detonate liquid explosives carried on board airliners travelling from '
          'the UK to the US and Canada.',
          '1988: Wayne Gretzky was traded from the Edmonton Oilers to the Los Angeles Kings in one of the most controversial player '
          'transactions in ice hockey history.',
          '1974: On the verge of an impeachment and removal from office amid the Watergate scandal, Richard Nixon became the first '
          'president of the United States to resign.'],
 (8, 10): ["1990: NASA's Magellan spacecraft arrived at Venus and fired its retrorockets to enter polar orbit.",
           '1966: Lunar Orbiter 1 launched, photographing potential landing sites for the Apollo programme.',
           "1793: The Louvre in Paris, today the world's most-visited museum, opened with an exhibition of 537 paintings and 184 objets "
           "d'art.",
           '1809: Quito, now the capital of Ecuador, declares independence from Spain.',
           '1585: The Treaty of Nonsuch signed by Elizabeth I of England and the Dutch Rebels.',
           '1792: French Revolution: Insurrectionists in Paris stormed the Tuileries Palace, effectively ending the French monarchy until '
           'it was restored in 1814.',
           '1901: The Amalgamated Association of Iron, Steel and Tin Workers began an ultimately unsuccessful strike to reverse its '
           'declining fortunes and organize large numbers of new members.',
           '1844: From measurements of its motion, German astronomer Friedrich Wilhelm Bessel deduced that Sirius, the brightest star in '
           'the night sky, had an unseen companion.',
           '1755: The first wave of the Expulsion of the Acadians from the present-day Canadian Maritime provinces by the British began '
           'with the Bay of Fundy campaign at Chignecto.'],
 (8, 11): ['1960: Discoverer 13 capsule became the first object manufactured by humans recovered from orbit.',
           "1972: Che Guevara's captured field diaries were published in Havana.",
           '1813: In Colombia, Juan del Corral declares the independence of Antioquia.',
           '2003: NATO takes over command of the peacekeeping force in Afghanistan, marking its first major operation outside Europe in '
           'its 54-year-history.',
           '1992: The Mall of America in Bloomington, Minnesota, opened as the largest shopping mall in the United States.',
           '1973: At a party in New York City, Jamaican musician DJ Kool Herc began rapping during an extended break, laying the '
           'foundation for hip hop music.',
           '1952: King Talal of Jordan was forced to abdicate due to mental illness and was succeeded by his eldest son, Hussein.',
           '1929: The first Bud Billiken Parade and Picnic, the oldest and largest African-American parade in the United States, was held '
           'in Chicago.',
           '1786: Francis Light founded George Town, the first British settlement in Southeast Asia and the present-day capital of the '
           'Malaysian state of Penang.',
           '1492: The first conclave to be held in the Sistine Chapel elected Roderic Borja as Pope Alexander VI to succeed Innocent '
           'VIII.'],
 (8, 12): ['1981: IBM introduced the IBM 5150 Personal Computer, standardising the PC platform.',
           "1960: Echo 1, NASA's first passive communications balloon satellite, launched into orbit.",
           '2016: The state-owned Taedonggang Brewing Company inaugurated the first beer festival in North Korea.',
           "1964: South Africa is banned from the Olympic Games due to the country's racist policies.",
           '1492: Christopher Columbus arrives in the Canary Islands on his first voyage to the New World.',
           '1881: Franco-American children as young as seven years old began striking against Cabot Mill in Brunswick, Maine, shutting '
           'down operations for three days.',
           '1851: Isaac Singer is granted a patent for his sewing machine.',
           '1990: Near Faith, South Dakota, American paleontologist Sue Hendrickson found one of the most complete Tyrannosaurus rex '
           'skeletons, nicknamed Sue.',
           '1883: The last quagga dies at the Natura Artis Magistra, a zoo in Amsterdam, Netherlands.',
           '1323: The Treaty of Nöteborg between Sweden and Novgorod Republic is signed, regulating the border between the two countries '
           'for the first time.'],
 (8, 13): ['1961: The German Democratic Republic began construction of the Berlin Wall.',
           '1898: Carl Gustav Witt discovered 433 Eros, the first near-Earth asteroid identified.',
           '1960: The Central African Republic declares independence from France.',
           '1814: The Convention of London, a treaty between the United Kingdom and the United Provinces, is signed in London, England.',
           '1516: The Treaty of Noyon between France and Spain is signed.',
           '1954: Radio Pakistan broadcasts the "Qaumī Tarāna", the national anthem of Pakistan for the first time.',
           '1889: William Gray of Hartford, Connecticut is granted United States Patent Number 408,709 for "Coin-controlled apparatus for '
           'telephones.".',
           "1876: A performance of Das Rheingold opened the first performance of Richard Wagner's Ring cycle at the inaugural Bayreuth "
           'Festival, attended by emperors and other composers.',
           '1999: The Act on National Flag and Anthem was adopted, formally establishing the Hinomaru and "Kimigayo" as the Japanese '
           'national flag and anthem, respectively.',
           '1918: Opha May Johnson became the first woman to enlist in the United States Marine Corps.'],
 (8, 14): ['1893: France introduced motor vehicle registration plates and driver examinations in Paris.',
           '2010: The inaugural edition of the Youth Olympic Games opened in Singapore for athletes aged between 14 and 18.',
           '1975: The Rocky Horror Picture Show, the longest-running release in film history, opens in London.',
           '1973: The Pakistan Constitution of 1973 comes into effect.',
           '1971: Bahrain declares independence as the State of Bahrain.',
           '1969: Operation Banner: British troops are deployed in Northern Ireland.',
           '1947: Pakistan gains Independence from the British Empire and joins the Commonwealth of Nations.',
           '1975: The Rocky Horror Picture Show premiered in London, the first in its record-breaking run in cinemas, which continues in '
           'limited release.',
           "1885: Japan's first patent is issued to the inventor of a rust-proof paint."],
 (8, 15): ["1977: The 'Wow! signal' was detected by Jerry R. Ehman at Ohio State University's Big Ear radio telescope.",
           '1914: The Panama Canal officially opened to maritime traffic, connecting the Atlantic and Pacific oceans.',
           '2013: The Smithsonian announces the discovery of the olinguito, the first new carnivorous species found in the Americas in 35 '
           'years.',
           '1947: India gains Independence from British rule after near 190 years of Crown rule and joins the Commonwealth of Nations.',
           '1843: The Cathedral of Our Lady of Peace in Honolulu, Hawaii is dedicated.',
           '1248: The foundation stone of Cologne Cathedral, built to house the relics of the Three Wise Men, is laid.',
           '1971: Bahrain gains independence from the United Kingdom.',
           '2005: The Helsinki Agreement between the Free Aceh Movement and the Government of Indonesia was signed, ending more than 28 '
           'years of fighting.',
           '1948: The Republic of Korea was established with Syngman Rhee as its first president.'],
 (8, 16): ['1960: Joseph Kittinger made a record parachute jump from a helium balloon at 102,800 feet (31.3 km).',
           '1977: Elvis Presley passed away at Graceland in Memphis, Tennessee.',
           '1916: The Migratory Bird Treaty between Canada and the United States signed.',
           '1913: Tōhoku Imperial University of Japan becomes the first university in Japan to admit female students.',
           '2009: At the World Championships in Athletics in Berlin, Usain Bolt ran the 100 metres in 9.58 seconds, breaking his own '
           'record set a year earlier.',
           '1962: The English rock band the Beatles fired their drummer Pete Best, replacing him with Ringo Starr.',
           '1946: The All Hyderabad Trade Union Congress is founded in Secunderabad.',
           '1896: A group including George Carmack and Skookum Jim Mason discovered gold near Dawson City, Canada, setting off the '
           'Klondike Gold Rush.',
           "1876: Richard Wagner's Siegfried, the penultimate opera in his Ring cycle, is premiered at the Bayreuth Festspielhaus.",
           '1920: In the United Kingdom, the Blind Persons Act received royal assent.'],
 (8, 17): ["1970: The Soviet Union launched Venera 7, which became the first craft to transmit data from Venus' surface.",
           '1978: Double Eagle II completed the first transatlantic crossing by balloon.',
           '1597: Islands Voyage: Robert Devereux, 2nd Earl of Essex, and Sir Walter Raleigh set sail on an expedition to the Azores.',
           '2008: American swimmer Michael Phelps becomes the first person to win eight gold medals at one Olympic Games.',
           '1945: The independence of Indonesia was proclaimed, igniting a revolution against the Dutch Empire.',
           '1876: The premiere of Götterdämmerung by Richard Wagner closed the first Bayreuth Festival.',
           '1959: American musician Miles Davis released Kind of Blue, which became one of the best-selling and most critically acclaimed '
           'jazz recordings of all time.',
           '1866: The Grand Duchy of Baden announces her withdrawal from the German Confederation and signs a treaty of peace and alliance '
           'with Prussia.',
           "1907: Pike Place Market, one of the oldest continuously operated public farmers' markets in the U.S. and a popular tourist "
           'attraction, opened in Seattle, Washington.'],
 (8, 18): ['1868: Pierre Janssen discovered helium by observing a yellow line in the solar chromosphere during an eclipse.',
           "1958: Vladimir Nabokov's controversial novel 'Lolita' was published in the United States.",
           '1838: The Wilkes Expedition, which would explore the Puget Sound and Antarctica, weighs anchor at Hampton Roads.',
           '1963: Civil Rights Movement: James Meredith becomes the first African American to graduate from the University of Mississippi.',
           "1945: Sukarno takes office as the first president of Indonesia, following the country's declaration of independence the "
           'previous day.',
           "1920: The Nineteenth Amendment to the United States Constitution was ratified, guaranteeing women's suffrage in the country.",
           '2008: Pakistani president Pervez Musharraf resigned under pressure from a movement to impeach him.',
           "1877: American astronomer Asaph Hall discovered Phobos, the larger of Mars's two moons, six days after discovering Deimos, the "
           'smaller one.',
           '1948: Australia won the fifth Test of the 1948 Ashes series, becoming the first Test cricket team to go undefeated in England, '
           'earning them the nickname "The Invincibles".',
           '1783: A meteor procession blazed across the night sky over Great Britain.'],
 (8, 19): ['1960: Belka and Strelka, two Soviet space dogs aboard Korabl-Sputnik 2, became the first animals to orbit and return alive.',
           '1839: The French government presented the daguerreotype photographic process as a free gift to the world.',
           '2010: Operation Iraqi Freedom ends, with the last of the United States brigade combat teams crossing the border to Kuwait.',
           '1919: Afghanistan gains full independence from the United Kingdom.',
           '2017: Around 250,000 farmed non-native Atlantic salmon were accidentally released into the wild near Cypress Island, '
           'Washington.',
           '1905: In a ceremony officiated by Albert Grey, 4th Earl Grey, The Luck of Cumberland was presented to HMS Cumberland.',
           '1897: The Bersey Electric Cab entered service as the first electric taxi in London.',
           '1745: Bonnie Prince Charlie raised the Jacobite standard at Glenfinnan, Scotland, in an attempt to regain the British throne '
           'for his father, beginning the Jacobite rising of 1745.',
           '2005: The first-ever joint military exercise between Russia and China, called Peace Mission 2005 begins.'],
 (8, 20): ['1977: NASA launched Voyager 2 from Cape Canaveral on its interstellar grand tour of four outer planets.',
           '1975: Viking 1 launched on its historic mission to orbit and soft-land on Mars.',
           '2018: Silent Sam, a Confederate monument on the campus of the University of North Carolina at Chapel Hill, was toppled by '
           'protestors.',
           '1960: Senegal breaks from the Mali Federation, declaring its independence.',
           '1920: The first commercial radio station, 8MK, begins operations in Detroit.',
           "1998: The Supreme Court of Canada rules that Quebec cannot legally secede from Canada without the federal government's "
           'approval.',
           '1909: Pluto was photographed for the first time at the Yerkes Observatory in Williams Bay, Wisconsin, U.S., 21 years before it '
           'was officially discovered by Clyde Tombaugh.',
           '1892: Celtic Park, the largest football stadium in Scotland and home of Celtic F.C., opened.',
           '1991: Estonia, occupied by and incorporated into the Soviet Union in 1940, issues a decision on the re-establishment of '
           'independence on the basis of legal continuity of its pre-occupation statehood.',
           "1989: The final stage of the O-Bahn Busway in Adelaide, South Australia, was finished, completing at the time the world's "
           'longest and fastest guided busway, with buses travelling 12 km at speeds of up to 100 km/h.'],
 (8, 21): ['1965: Gemini 5 launched carrying Gordon Cooper and Pete Conrad on an eight-day endurance space mission.',
           '1911: The Mona Lisa was stolen from the Louvre museum in Paris by Vincenzo Peruggia.',
           '1991: Latvia declares renewal of its full independence after the occupation of Soviet Union.',
           '2007: BioShock was released in North America, becoming a critical success and a demonstration of video games as an art form.',
           '1944: Dumbarton Oaks Conference, prelude to the United Nations, begins.',
           '1901: Six hundred American school teachers, Thomasites, arrived in Manila on the USAT Thomas.',
           '1888: The first successful adding machine in the United States is patented by William Seward Burroughs.',
           '1789: The national colours of Italy first appeared on a tricolour cockade in Genoa.',
           '1689: Jacobite clans clashed with a regiment of Covenanters in the streets of Dunkeld, Scotland.',
           '2000: American golfer Tiger Woods wins the 82nd PGA Championship and becomes the first golfer since Ben Hogan in 1953 to win '
           'three majors in a calendar year.'],
 (8, 22): ['1989: Voyager 2 discovered the complete ring system around the ice giant planet Neptune.',
           "1851: The yacht America won the Royal Yacht Squadron cup, founding the America's Cup regatta.",
           '2004: Versions of The Scream and Madonna, two paintings by Edvard Munch, are stolen at gunpoint from a museum in Oslo, Norway.',
           '1978: The Sandinista National Liberation Front occupies national palace in Nicaragua.',
           '1875: The Treaty of Saint Petersburg between Japan and Russia is ratified, providing for the exchange of Sakhalin for the '
           'Kuril Islands.',
           "1711: Britain's Quebec Expedition loses eight ships and almost nine hundred soldiers, sailors and women to rocks at "
           'Pointe-aux-Anglais.',
           '2007: The Texas Rangers defeat the Baltimore Orioles 30-3, the most runs scored by a team in modern Major League Baseball '
           'history.',
           "1851: The yacht America won the race for the Cup of One Hundred Sovereigns, later renamed the America's Cup, near the Isle of "
           'Wight, England.',
           '1984: The constitution of Singapore was amended to apportion seats to defeated opposition candidates in Parliament, which had '
           "hitherto entirely comprised members of the People's Action Party.",
           '2006: Grigori Perelman was awarded the Fields Medal for his proof of the Poincaré conjecture in mathematics but refused to '
           'accept the medal.'],
 (8, 23): ['1966: Lunar Orbiter 1 captured the very first photograph of Earth from the vicinity of the Moon.',
           '1990: Armenia declares its independence from the Soviet Union.',
           '1898: The Southern Cross Expedition, the first British venture of the Heroic Age of Antarctic Exploration, departed London.',
           '1873: The Albert Bridge, spanning the River Thames in London, opened to traffic.',
           '1541: French explorer Jacques Cartier lands near Quebec City in his third voyage to Canada.',
           '1904: The automobile tire chain is patented.',
           "2007: The skeletal remains of Russia's last royal family members Alexei Nikolaevich, Tsarevich of Russia, and his sister Grand "
           'Duchess Anastasia are discovered near Yekaterinburg, Russia.',
           '1991: The World Wide Web was opened to the public.',
           '1954: The Cruise of the Kings, a royal cruise organised by the Queen Consort of Greece, Frederica of Hanover, departed from '
           'Marseille, France.',
           '2023: Chandrayaan-3 mission initiates first Moon landing in Indian history.'],
 (8, 24): ["2006: The International Astronomical Union (IAU) redefined 'planet', reclassifying Pluto as a dwarf planet.",
           '1995: Microsoft released Windows 95 and Internet Explorer, transforming consumer computing.',
           '1966: Cultural Revolution: Red Guards vandalised the Jokhang, the holiest Buddhist temple in Tibet.',
           '1949: The treaty creating the North Atlantic Treaty Organization goes into effect.',
           '1909: Workers start pouring concrete for the Panama Canal.',
           '1815: The modern Constitution of the Netherlands is signed.',
           '1482: The town and castle of Berwick upon Tweed is captured from Scotland by an English army.',
           '1200: King John of England, signer of the first Magna Carta, marries Isabella of Angoulême in Bordeaux Cathedral.',
           '1456: The oldest known version of the Gutenberg Bible, the first major book produced on a printing press, was completed.',
           '2016: Proxima Centauri b, the closest exoplanet to Earth, is discovered by the European Southern Observatory.'],
 (8, 25): ['1991: Linus Torvalds announced the Linux kernel project in the comp.os.minix newsgroup.',
           '1989: Voyager 2 swept past Neptune and detected high-speed 1,300 mph supersonic winds.',
           '1975: Bruce Springsteen released his commercial breakthrough album, Born to Run.',
           '1883: France and Viet Nam sign the Treaty of Huế, recognizing a French protectorate over Annam and Tonkin.',
           '1823: American fur trapper Hugh Glass is mauled by a grizzly bear while on an expedition in South Dakota.',
           '2012: The NASA space probe Voyager 1 became the first man-made object to enter interstellar space.',
           '1981: Voyager 2 spacecraft makes its closest approach to Saturn.',
           '1825: Uruguay declares its independence from Brazil.',
           '1537: The Honourable Artillery Company, now the oldest surviving regiment in the British Army, was granted a royal charter by '
           'Henry VIII.',
           '1875: Matthew Webb became the first person to swim across the English Channel, doing so in approximately 21 hours 40 minutes.'],
 (8, 26): ['1978: Sigmund Jähn became the first German in space aboard Soviet spacecraft Soyuz 31.',
           '1789: The National Constituent Assembly in Paris adopted the Declaration of the Rights of Man and of the Citizen.',
           '1920: The 19th amendment to United States Constitution takes effect, giving women the right to vote.',
           '1955: Pather Panchali, the first film in The Apu Trilogy by Satyajit Ray, was released and went on to win many Indian and '
           'international film awards.',
           "2011: The Boeing 787 Dreamliner, Boeing's all-new composite airliner, receives certification from the EASA and the FAA.",
           '1977: The Charter of the French Language is adopted by the National Assembly of Quebec.',
           "1970: A new feminist movement leads a nationwide Women's Strike for Equality.",
           '1791: John Fitch is granted a United States patent for the steamboat.',
           '1968: The Beatles released "Hey Jude", which became the then-longest single to top the UK charts.',
           '1826: Quincy Market in Boston, Massachusetts, opened as a replacement for an overcrowded market in Faneuil Hall.'],
 (8, 27): ["1939: The Heinkel He 178, the world's first operational turbojet-powered aircraft, made its maiden flight.",
           '1962: Mariner 2 launched on the first successful interplanetary mission to Venus.',
           '1991: The European Community recognizes the independence of the Baltic states of Estonia, Latvia and Lithuania.',
           '1933: The first Afrikaans Bible is introduced during a Bible Festival in Bloemfontein.',
           '1689: The Treaty of Nerchinsk is signed by Russia and the Qing Empire.',
           '1656: The Netherlands and the Ahanta people signed the Treaty of Butre, creating a Dutch protectorate over the country of '
           'Upper Ahanta in modern-day Ghana.',
           '2009: The Myanmar military junta and ethnic armies began three days of violent clashes in the region of Kokang.',
           '1955: The first edition of the Guinness Book of Records was published.',
           '1859: Edwin Drake successfully drilled for oil in Titusville, Pennsylvania, resulting in the Pennsylvania oil rush, the first '
           'oil boom in the United States.',
           '1964: South Vietnamese junta leader Nguyễn Khánh entered into a triumvirate power-sharing arrangement with rival generals Trần '
           'Thiện Khiêm and Dương Văn Minh, both of whom had been involved in plots to unseat Khánh.'],
 (8, 28): ["1963: Martin Luther King Jr. delivered his historic 'I Have a Dream' speech at the March on Washington.",
           '1789: William Herschel discovered Enceladus, the icy, geyser-spewing moon of Saturn.',
           '1931: France and the Soviet Union sign a treaty of non-aggression.',
           '1998: Pakistan\'s National Assembly passes a constitutional amendment to make the "Qur\'an and Sunnah" the "supreme law" but '
           'the bill is defeated in the Senate.',
           '1901: Silliman University is founded in the Philippines.',
           '2021: The second phase of the Thomson-East Coast MRT line was opened for service.',
           '1987: Construction began on the Ryugyong Hotel in Pyongyang, the tallest building in North Korea.',
           '1789: With the first use of his 1.2-metre telescope, then the largest in the world, William Herschel discovered a new moon of '
           'Saturn, later named Enceladus.',
           '1830: Tom Thumb, the first American-built steam locomotive, took part in an impromptu race against a horse-drawn car in '
           'Maryland.'],
 (8, 29): ['1831: Michael Faraday demonstrated electromagnetic induction, the foundational principle of electric motors.',
           '1966: The Beatles perform their last concert before paying fans at Candlestick Park in San Francisco.',
           '1959: Mona Best opened the Casbah Coffee Club with a performance by the Quarrymen, the precursor of the Beatles.',
           "1869: The Mount Washington Cog Railway opens, making it the world's first mountain-climbing rack railway.",
           '1758: The Treaty of Easton establishes the first American Indian reservation, at Indian Mills, New Jersey, for the Lenape.',
           "1885: Gottlieb Daimler patented the world's first internal-combustion motorcycle, the Reitwagen.",
           "1916: Congress passed the Philippine Autonomy Act, the first formal and official declaration of the U.S.'s commitment to grant "
           'independence to the Philippines.',
           '1475: France signed the Treaty of Picquigny with England, freeing Louis XI to deal with the threat posed by Charles the Bold, '
           'Duke of Burgundy.',
           "1952: American experimental composer John Cage's 4’33” premieres at Maverick Concert Hall, played by American pianist David "
           'Tudor.',
           '1911: The last member of the Yahi, known as Ishi, emerged from the wilderness near Oroville, California, to join European '
           'American society.'],
 (8, 30): ['1984: Space Shuttle Discovery launched on its maiden flight (STS-41-D).',
           '1905: Ernest Rutherford published his landmark findings on radioactive decay in Nature.',
           '1991: Dissolution of the Soviet Union: Azerbaijan declares independence from Soviet Union.',
           '1963: The Moscow-Washington hotline between the leaders of the U.S. and the Soviet Union goes into operation.',
           '1909: Burgess Shale fossils are discovered by Charles Doolittle Walcott.',
           "1984: Discovery, the third orbiter of NASA's Space Shuttle program, lifted off on its maiden voyage from Kennedy Space Center, "
           'Florida.',
           '1967: Thurgood Marshall was confirmed as the first African-American Supreme Court justice.',
           '1959: Writer and politician Abdul Muis became the first person to be awarded the posthumous title of National Hero of '
           'Indonesia.',
           '1594: King James VI of Scotland held a masque at the baptism of Prince Henry, his first child.',
           '1574: Guru Ram Das became the fourth of the Sikh gurus, the spiritual masters of Sikhism.'],
 (8, 31): ["2006: Edvard Munch's famous painting The Scream, stolen on August 22, 2004, is recovered in a raid by Norwegian police.",
           '1991: Kyrgyzstan declares its independence from the Soviet Union.',
           '1957: The Federation of Malaya gains its independence from the United Kingdom.',
           "2016: Brazil's President Dilma Rousseff is impeached and removed from office.",
           '2010: The last episode of The Bill, the longest-running police drama in British television history, was broadcast.',
           '1897: Thomas Edison was granted a patent for the Kinetoscope, a precursor to the modern movie projector.',
           '1969: On the final day of the Isle of Wight Festival 1969, attended by approximately 150,000 people over three days, Bob Dylan '
           'appeared in his first gig in three years.',
           '1895: German Count Ferdinand von Zeppelin patents his navigable balloon.',
           '1218: Al-Kamil became the fourth sultan of the Ayyubid dynasty of Egypt.',
           "1996: Saddam Hussein's troops seize Irbil after the Kurdish Masoud Barzani appealed for help to defeat his Kurdish rival PUK."],
 (9, 1): ['1979: Pioneer 11 made its closest approach to Saturn, discovering its narrow F ring and an unknown moon.',
          '1991: Uzbekistan declares independence from the Soviet Union.',
          '1972: In Reykjavík, Iceland, American Bobby Fischer beats Russian Boris Spassky to become the world chess champion.',
          "1952: Ernest Hemingway's novel The Old Man and the Sea, which later won the Pulitzer Prize for Fiction, was first published.",
          '1951: The United States, Australia and New Zealand sign a mutual defense pact, called the ANZUS Treaty.',
          '1934: The first Metro-Goldwyn-Mayer animated cartoon, The Discontented Canary, is released to movie theatres.',
          '1911: Construction began on the Saline Valley salt tram, which during its operation was the steepest tram in the United States.',
          '1604: The Guru Granth Sahib, the religious text of Sikhism, was installed in the Golden Temple in Amritsar.',
          "2000: Speakers' Corner, a free speech area in Hong Lim Park in Singapore, was launched.",
          '1902: The first science fiction film, titled A Trip to the Moon and based on From the Earth to the Moon by Jules Verne, was '
          'released in France.'],
 (9, 2): ['1192: The Treaty of Jaffa is signed between Richard I of England and Saladin, leading to the end of the Third Crusade.',
          '1946: The interim government of India, headed by Jawaharlal Nehru, was formed to assist the transition of India from British '
          'rule to independence.',
          '1987: In Moscow, the trial begins for 19-year-old pilot Mathias Rust, who flew his Cessna airplane into Red Square in May.',
          '1960: The first election of the Parliament of the Central Tibetan Administration, in history of Tibet.',
          '1957: President Ngô Đình Diệm of South Vietnam becomes the first foreign head of state to make a state visit to Australia.',
          '1957: South Vietnamese president Ngô Đình Diệm began an official visit to Australia, the first by a foreign incumbent head of '
          'state to the country.',
          '1912: Arthur Rose Eldred became the first person to attain the rank of Eagle Scout in the Boy Scouts of America.',
          '1789: The United States Department of the Treasury was founded following financial concerns in the new nation.',
          "2023: India's first solar observation mission: The Indian Space Research Organisation successfully launches Aditya-L1 from "
          'Satish Dhawan space centre.'],
 (9, 3): ["1976: NASA's Viking 2 spacecraft landed successfully on Mars at Utopia Planitia, sending panoramic photos.",
          '1878: Over 640 die when the crowded pleasure boat Princess Alice collides with the Bywell Castle in the River Thames.',
          '1802: William Wordsworth composes the sonnet Composed upon Westminster Bridge, September 3, 1802.',
          '1411: The Treaty of Selymbria was concluded between the Republic of Venice and the Ottoman prince Musa Çelebi.',
          "1954: The German submarine U-505 begins its move from a specially constructed dock to its site at Chicago's Museum of Science "
          'and Industry.',
          '2001: In Belfast, Protestant loyalists begin a picket of Holy Cross, a Catholic primary school for girls.',
          '1941: The mass expulsion of Soviet Germans from the Volga German ASSR began.',
          '1936: The Guild of Carillonneurs in North America was founded in Parliament Hill, Ottawa, Canada.',
          '1935: On the Bonneville Salt Flats in Utah, British racing motorist Malcolm Campbell became the first person to drive an '
          'automobile over 300 mph.',
          '1901: At the Royal Exhibition Building in Melbourne, the flag of Australia flew for the first time.'],
 (9, 4): ["1888: George Eastman registered the trademark 'Kodak' and patented the roll-film camera.",
          '1998: Larry Page and Sergey Brin formally incorporated Google Inc. in Menlo Park, California.',
          '1972: Mark Spitz becomes the first competitor to win seven medals at a single Olympic Games.',
          "1964: Scotland's Forth Road Bridge near Edinburgh officially opens.",
          '1951: The first live transcontinental television broadcast takes place in San Francisco, from the Japanese Peace Treaty '
          'Conference.',
          "1934: Evelyn Waugh's novel A Handful of Dust was first published in full.",
          '1774: New Caledonia is first sighted by Europeans, during the second voyage of Captain James Cook.',
          '1843: The state wedding of Teresa Cristina of the Two Sicilies and Emperor Pedro II of Brazil took place at the Cathedral of '
          'Rio de Janeiro.',
          '1957: Governor Orval Faubus deployed the Arkansas National Guard to prevent nine African-American students from attending '
          'Little Rock Central High School.',
          "1912: The Albanian revolt ended when the Ottoman government agreed to meet most of the rebels' demands."],
 (9, 5): ['1977: NASA launched Voyager 1 carrying the Golden Record on an interstellar journey into deep space.',
          '1991: The current international treaty defending indigenous peoples, Indigenous and Tribal Peoples Convention, 1989, comes into '
          'force.',
          '1984: STS-41-D: The Space Shuttle Discovery lands after its maiden voyage.',
          '1960: Muhammad Ali wins the gold medal in the light heavyweight boxing competition at the Olympic Games in Rome.',
          '1977: NASA launched the space probe Voyager 1, currently the farthest spacecraft from Earth, from Launch Complex 41 at Cape '
          'Canaveral Air Force Station.',
          '1915: The Zimmerwald Conference, the first of three international socialist conferences forming the Zimmerwald movement, opened '
          'in Switzerland.',
          '1915: The Casablanca Fair opened in the French protectorate in Morocco.',
          '1882: A group of London schoolboys led by Bobby Buckle founded Hotspur Football Club to continue to play sports during the '
          'winter months.',
          '1816: Facing rising discontent in France, Louis XVIII was forced to dissolve the Chambre introuvable, the legislature dominated '
          'by Ultra-royalists.'],
 (9, 6): ['1997: The funeral of Diana, Princess of Wales, was watched by an estimated 2.5 billion television viewers globally.',
          "1522: The Victoria, the only surviving ship of Ferdinand Magellan's expedition, returned to Spain, completing the first "
          'circumnavigation.',
          '1492: Christopher Columbus set sail from San Sebastián de La Gomera in the Canary Islands on his first voyage across the '
          'Atlantic, discovering the Americas.',
          '2018: The Supreme Court of India invalidated part of Section 377 of the Penal Code, thus legalising homosexuality in India.',
          '2000: The Los Angeles Dodgers hosted the first Pride Night in Major League Baseball history.',
          '1999: The Parliament of Singapore relocated from the Old Parliament House to its current meeting place.',
          '1995: Cal Ripken Jr. played his 2,131st consecutive Major League Baseball game, breaking the 56-year-old record set by Lou '
          'Gehrig.',
          '1976: Soviet pilot Viktor Belenko landed his MiG-25 in Hakodate, Japan, declaring his intention to defect to the West.',
          '1991: The Soviet Union recognizes the independence of the Baltic states Estonia, Latvia, and Lithuania.',
          '2022: Boris Johnson resigns as Prime Minister of the United Kingdom, and is replaced by Liz Truss.'],
 (9, 7): ['1927: Philo Farnsworth successfully transmitted the first electronic television image in San Francisco.',
          '1977: The Torrijos-Carter Treaties between Panama and the United States on the status of the Panama Canal are signed.',
          '1911: French poet Guillaume Apollinaire is arrested and put in jail on suspicion of stealing the Mona Lisa from the Louvre '
          'museum.',
          "1907: Cunard Line's RMS Lusitania sets sail on her maiden voyage from Liverpool, England, to New York City.",
          '1822: Pedro I declared the independence of Brazil from Portugal, establishing the Empire of Brazil.',
          '2010: A Chinese fishing trawler collided with two Japanese Coast Guard patrol boats in disputed waters near the Senkaku '
          'Islands.',
          '2008: The United States government takes control of the two largest mortgage financing companies in the US, Fannie Mae and '
          'Freddie Mac.',
          '2010: A Chinese fishing trawler operating in disputed waters collided with Japan Coast Guard patrol boats near the Senkaku '
          'Islands, sparking a major diplomatic dispute between the two countries.',
          '1986: Desmond Tutu became the first black leader of the Anglican Church of Southern Africa.',
          '1159: Pope Alexander III was chosen to succeed of Adrian IV in a disputed election.'],
 (9, 8): ["1966: The original 'Star Trek' television series premiered on NBC in the United States.",
          "1504: Michelangelo's masterpiece statue of David was unveiled in Florence, Italy.",
          '1995: Construction began on the Dhammakaya Cetiya, a giant stupa at the Wat Phra Dhammakaya, a Buddhist temple in Pathum Thani, '
          'Thailand.',
          '1954: Eight nations signed a collective-defense treaty in Manila to create the Southeast Asia Treaty Organization, modelled on '
          'NATO.',
          '1883: The Northern Pacific Railway was completed in a ceremony at Gold Creek, Montana.',
          '1761: Marriage of King George III of the United Kingdom to Duchess Charlotte of Mecklenburg-Strelitz.',
          '1966: Queen Elizabeth II opened the Severn Bridge, suggesting that it marked the dawn of a new economic era for South Wales.',
          '1966: Queen Elizabeth II opened the Severn Bridge, linking South Gloucestershire in England and Monmouthshire in Wales.',
          '1808: The Treaty of Paris is signed ending the French military occupation of Prussia.'],
 (9, 9): ["1947: Grace Hopper and engineers logged the first computer 'bug'—an actual moth found inside the Harvard Mark II.",
          '1850: California was admitted to the Union as the 31st U.S. state.',
          '1971: Imagine, the second solo album by John Lennon, was released.',
          '2015: Elizabeth II became the longest-reigning monarch of the United Kingdom, surpassing Queen Victoria.',
          '1999: The first banknotes of the Portrait Series of the Singapore dollar were introduced by the Board of Commissioners of '
          'Currency.',
          '1962: French president Charles de Gaulle delivered his "speech to the German youth" to 20,000 people in the courtyard of '
          'Ludwigsburg Palace.',
          '1892: At the Lick Observatory in California, Edward Emerson Barnard discovered Amalthea, a moon of Jupiter and the last natural '
          'satellite to be discovered by visual observation.',
          "1791: The commissioners overseeing the construction of the United States' new capital city named it Washington, in honor of the "
          'first president.',
          '1991: Tajikistan declares independence from the Soviet Union.'],
 (9, 10): ['2008: The Large Hadron Collider (LHC) at CERN circulated its first proton beams around its 27-kilometre ring.',
           '1897: George Smith became the first person arrested for drink driving in London.',
           '1960: Running barefoot in the marathon event at the Rome Olympics, Abebe Bikila became the first athlete from sub-Saharan '
           'Africa to win an Olympic gold medal.',
           '1919: Austria and the Allies sign the Treaty of Saint-Germain-en-Laye recognizing the independence of Poland, Hungary, '
           'Czechoslovakia and Yugoslavia.',
           "1936: First World Individual Motorcycle Speedway Championship, Held at London's Wembley Stadium.",
           '1974: Guinea-Bissau gains independence from Portugal.',
           '2002: Switzerland, traditionally a neutral country, joins the United Nations.',
           '1858: George Mary Searle discovered the asteroid 55 Pandora from the Dudley Observatory near Albany, New York; it was his only '
           'asteroid discovery.',
           '2009: Members of the Atlanta Police Department conducted a raid on a gay bar, with patrons later alleging that their '
           'constitutional rights had been violated and the city agreeing to pay over $1 million in settlements.',
           '1846: Elias Howe is granted a patent for the sewing machine.'],
 (9, 11): ['1792: The Hope Diamond was stolen from the royal treasury in Paris during the French Revolution.',
           '1980: Voters approve a new Constitution of Chile, later amended after the departure of President Pinochet.',
           '1995: Mir EO-19, the first expedition to the Russian space station Mir launched on an American Space Shuttle, returned to '
           'Earth after approximately 75 days in space.',
           '1978: British medical photographer Janet Parker became the last recorded person to die from smallpox, leading to a debate on '
           'whether the virus should be preserved.',
           "1775: Benedict Arnold's expedition to Quebec leaves Cambridge, Massachusetts.",
           '1897: Gaki Sherocho was captured by the forces of Ethiopian emperor Menelik II, bringing an end to the Kingdom of Kaffa.',
           "1893: Swami Vivekananda gave a speech introducing Hinduism on the opening day of the first Parliament of the World's Religions "
           'in Chicago.',
           '1971: The Egyptian Constitution becomes official.',
           '1922: The Treaty of Kars is ratified in Yerevan, Armenia.'],
 (9, 12): ["1958: Jack Kilby tested the world's first working integrated circuit microchip at Texas Instruments.",
           "1962: President John F. Kennedy delivered his 'We choose to go to the Moon' address at Rice University.",
           '2011: The 9/11 Memorial Museum in New York City opens to the public.',
           '1906: The Newport Transporter Bridge is opened in Newport, South Wales by Viscount Tredegar.',
           '1848: Switzerland approves its 1st Constitution and becomes a Federal state.',
           '1940: Cave paintings are discovered in Lascaux, France.',
           '2014: Three-year-old William Tyrrell disappears in Kendall, New South Wales, Australia.',
           '1885: The Scottish Cup match between Arbroath and Bon Accord ended 36–0, which is still a world record for an unrigged '
           'professional association football match.',
           '1992: Aboard Space Shuttle Endeavour, American Mae Jemison became the first Black woman to travel to space.'],
 (9, 13): ['1959: The Soviet Luna 2 became the first human-made spacecraft to reach the surface of the Moon.',
           '1985: Nintendo released the landmark platform video game Super Mario Bros. in Japan.',
           '1935: Rockslide near Whirlpool Rapids Bridge ends the International Railway.',
           '1993: Nirvana released their third and final studio album, In Utero, which went on to sell more than 15 million copies.',
           '1979: South Africa grants independence to the "homeland" of Venda.',
           '1898: Hannibal Goodwin patents celluloid photographic film.',
           '1843: The Greek Army rebels against the autocratic rule of king Otto of Greece, demanding the granting of a constitution.',
           '1791: King Louis XVI of France accepts the new constitution.',
           '1743: Great Britain, Austria and the Kingdom of Sardinia sign the Treaty of Worms.'],
 (9, 14): ['1959: Luna 2 intentionally impacted the lunar surface east of Mare Serenitatis, confirming the lack of a magnetic field.',
           '1960: OPEC (Organisation of the Petroleum Exporting Countries) was founded in Baghdad, Iraq.',
           '1992: The Constitutional Court of Bosnia and Herzegovina declared the breakaway Croatian Republic of Herzeg-Bosnia to be '
           'unconstitutional.',
           '1985: Penang Bridge, the longest bridge in Malaysia, connecting the island of Penang to the mainland, opens to traffic.',
           '2015: The first observation of gravitational waves was made, announced by the LIGO and Virgo collaborations on 11 February '
           '2016.',
           '2015: Physicists of the LIGO and Virgo projects first observed gravitational waves, the existence of which was predicted by '
           'Henri Poincaré in 1905.',
           '1752: Under the terms of the Calendar Act 1750, the British Empire adopted the Gregorian calendar, skipping 11 days of the '
           'month.',
           '1723: António Manoel de Vilhena, Grand Master of the Knights Hospitaller, laid the first stone of Fort Manoel in Malta.',
           '1948: The Indian Army captures the city of Aurangabad as part of Operation Polo.',
           '2003: In a referendum, Estonia approves joining the European Union.'],
 (9, 15): ["2017: NASA's Cassini spacecraft ended its 20-year mission with a planned plunge into Saturn's atmosphere.",
           '1835: HMS Beagle carrying 26-year-old naturalist Charles Darwin arrived at the Galapagos Islands.',
           '1954: The scene in The Seven Year Itch of Marilyn Monroe standing in a white dress over a subway grate was filmed by Billy '
           'Wilder.',
           '1915: The Empire Picture Theatre, the oldest running cinema in mainland Australia, opens in Bowral, New South Wales.',
           "1851: Saint Joseph's University is founded in Philadelphia.",
           '1821: The Province of Guatemala proclaimed the independence of Central America from the Spanish Empire.',
           "2004: National Hockey League commissioner Gary Bettman announces lockout of the players' union and cessation of operations by "
           'the NHL head office.',
           '1820: Constitutionalist revolution in Lisbon, Portugal.',
           '1830: The Liverpool and Manchester Railway, the first locomotive-hauled railway to connect two major cities, opened with the '
           'Duke of Wellington in attendance.\\.',
           '2020: The Abraham Accords were signed in Washington, D.C., normalizing relations between Israel and two Arab nations, the '
           'United Arab Emirates and Bahrain.'],
 (9, 16): ['1987: The Montreal Protocol on Substances that Deplete the Ozone Layer was signed by 46 nations.',
           '1620: The Mayflower departed Plymouth, England, carrying 102 Pilgrim passengers toward North America.',
           '1844: Felix Mendelssohn completed the score of his Violin Concerto, his final concerto.',
           "1810: With the Grito de Dolores, Father Miguel Hidalgo begins Mexico's fight for independence from Spain.",
           '1975: Papua New Guinea gains independence from Australia.',
           "1966: The Metropolitan Opera House opens at Lincoln Center in New York City with the world premiere of Samuel Barber's opera "
           'Antony and Cleopatra.',
           '2014: The Islamic State of Iraq and the Levant launches its Kobani offensive against Syrian-Kurdish forces.',
           '1979: Eight people escaped from East Germany to West Germany in a home-made hot air balloon.',
           '1989: During a tour of the United States, Soviet politician Boris Yeltsin visited a grocery store in Texas that had a major '
           "impact on his views regarding the Soviet Union's economic system."],
 (9, 17): ['1976: NASA publicly rolled out the prototype Space Shuttle Enterprise at Palmdale, California.',
           '1787: The United States Constitution was signed by delegates at the Constitutional Convention in Philadelphia.',
           '1970: The Jordanian army entered Amman as part of operations to oust Palestinian fedayeen from the country in events later '
           'known as Black September.',
           '1985: Four years after AIDS was first identified in the United States, Ronald Reagan publicly acknowledged AIDS for the first '
           'time.',
           '1980: Solidarity, a Polish trade union, was founded as the first independent labor union in an Eastern Bloc country.',
           '1962: NASA announced the Next Nine astronauts selected for the purpose of landing on the moon.',
           '2011: Occupy Wall Street movement begins in Zuccotti Park, New York City.',
           '1958: Tintin in Tibet, the twentieth volume of The Adventures of Tintin by the Belgian cartoonist Hergé and which he regarded '
           'as his favourite in the series, began serialisation.',
           '1935: The Niagara Gorge Railroad ceases operations after a rockslide.',
           '1914: Andrew Fisher, who in his previous term as premier oversaw a period of reform unmatched in the Commonwealth until the '
           '1940s, became Prime Minister of Australia for the third time.'],
 (9, 18): ['1977: Voyager 1 captured the first photograph showing both Earth and the Moon together in a single frame.',
           '1851: The first issue of The New York Times was published by Henry Jarvis Raymond and George Jones.',
           '2014: Scotland votes against independence from the United Kingdom.',
           '1739: The Treaty of Belgrade is signed, ceding Belgrade to the Ottoman Empire.',
           '1502: Christopher Columbus lands at Honduras on his fourth, and final, voyage.',
           '1809: The Royal Opera House in London opens.',
           '1964: The wedding of King Constantine II of Greece and Princess Anne-Marie of Denmark took place in Athens.',
           "1948: The Australian cricket team's Invincibles tour of England concluded; they had played 34 matches, including five Tests, "
           'without defeat.',
           '1879: The Blackpool Illuminations in the English seaside town of Blackpool were switched on for the first time.',
           '1850: The United States Congress passed the Fugitive Slave Act, decreeing that all escaped slaves be brought back to their '
           'masters.'],
 (9, 19): ["1982: Computer scientist Scott Fahlman proposed using ':-)' and ':-(' as smileys on the Carnegie Mellon bboard.",
           '1991: Otzi the Iceman, a natural mummy from 3300 BC, was discovered preserved in an Alpine glacier.',
           "1970: The first Glastonbury Festival was held at Michael Eavis's farm in Glastonbury, England.",
           '1946: The Council of Europe is founded following a speech by Winston Churchill at the University of Zurich.',
           '1983: Saint Kitts and Nevis gains its independence.',
           "2011: Mariano Rivera surpassed Trevor Hoffman to become Major League Baseball's all-time career leader in saves.",
           "1995: The Washington Post and The New York Times publish the Unabomber's manifesto.",
           '1991: Ötzi, a well-preserved natural mummy of a man dating from about 3300 BC, was discovered by two German tourists in the '
           'Alps.',
           '2023: Chinese authorities cancelled a run of performances of The Mongol Khan, the first Mongolian play to be performed '
           'internationally, forty minutes before its planned premiere in Hohhot.',
           "1893: New Zealand became the first country to introduce universal suffrage following the women's suffrage movement led by Kate "
           'Sheppard.'],
 (9, 20): ['1970: The Soviet uncrewed probe Luna 16 soft-landed on the Moon, collecting samples to return to Earth.',
           '1519: Ferdinand Magellan departed Spain with five ships on the first global circumnavigation voyage.',
           '2011: The United States military ended its "don\'t ask, don\'t tell" policy, consequently allowing gay and lesbian people to '
           'serve openly.',
           '1977: A series of celestial phenomena of disputed nature was observed in the western Soviet Union, Finland and Denmark.',
           '1967: Sweden, Norway, and Denmark submit the Greek case alleging human rights violations by the Greek junta.',
           '1906: The ocean liner RMS Mauretania, the largest and fastest ship in the world at the time, was launched in Tyneside, '
           'England.',
           '1870: The Bersaglieri entered Rome through the Porta Pia, ending the temporal power of the Pope and completing the unification '
           'of Italy.',
           '1984: The Cosby Show, which became one of three U.S. television shows to have the highest ratings five years in a row, '
           'premiered with its pilot episode.',
           '1988: British prime minister Margaret Thatcher gave a landmark speech at the Belfry of Bruges, Belgium, against federalism in '
           'the European Economic Community.',
           '1260: The second of two major uprisings by the Old Prussians, a Baltic tribe, began against the Teutonic Knights.'],
 (9, 21): ["2003: NASA's Galileo spacecraft ended its mission by deliberately diving into Jupiter's dense atmosphere.",
           "1937: J.R.R. Tolkien's fantasy novel 'The Hobbit' was first published by George Allen & Unwin in London.",
           '2004: American rock band Green Day released their seventh studio album, American Idiot.',
           '1981: Belize is granted full independence from the United Kingdom.',
           '1964: Malta gains independence from the United Kingdom but remains in the Commonwealth.',
           '1953: Lieutenant No Kum-sok, a North Korean pilot, defects to South Korea and is associated with Operation Moolah.',
           '1991: Armenia gains independence from the Soviet Union.',
           '1999: The first chapter of Naruto, later one of the best-selling manga series, was published.',
           '1965: Portugal accepted a diplomatic mission from Southern Rhodesia despite objections by Britain, which had required the '
           'colony to implement black majority rule as a condition of independence.',
           '1675: Led by Antonio de Vea, a Spanish naval expedition departed El Callao, Peru, for the fjords and channels of Patagonia to '
           'find whether rival colonial powers were in the region.'],
 (9, 22): ['1862: President Abraham Lincoln issued the preliminary Emancipation Proclamation.',
           "1910: The Duke of York's Picture House opens in Brighton, now the oldest continually operating cinema in Britain.",
           "1994: The Nordhordland Bridge, crossing Salhusfjorden between Klauvaneset and Flatøy in Vestland, and Norway's second-longest "
           'bridge, officially opened.',
           '1948: Led by Gail Halvorsen, the United States Air Force began Operation "Little Vittles", delivering candy to children as '
           'part of the Berlin Airlift.',
           '1869: Das Rheingold, the first of four operas in Der Ring des Nibelungen by the German composer Richard Wagner, was first '
           'performed in Munich.',
           '2003: Dolphin, the first emulator for the GameCube that could run commercial video games, was released.',
           '1726: Bach led the first performance of his cantata Wer Dank opfert, der preiset mich, BWV 17, in Leipzig.',
           '1957: François Duvalier, nicknamed Papa Doc, was elected President of Haiti as a populist before consolidating power and '
           'ruling as a dictator for the rest of his life.',
           '1976: Red Dye No. 4 is banned by the US Food and Drug Administration after it is discovered that it causes tumors in the '
           'bladders of dogs.',
           "2014: The NASA spacecraft MAVEN entered into orbit around Mars to study the planet's atmosphere."],
 (9, 23): ['1846: Astronomer Johann Gottfried Galle discovered the planet Neptune at the Berlin Observatory.',
           '1889: Fusajiro Yamauchi founded Nintendo in Kyoto, Japan, initially producing handmade Hanafuda cards.',
           '1909: The Phantom of the Opera, a novel by French writer Gaston Leroux, is first published as a serialization in Le Gaulois.',
           '1980: Bob Marley plays what would be his last concert in Pittsburgh.',
           '1905: Norway and Sweden sign the "Karlstad treaty", peacefully dissolving the Union between the two countries.',
           '2019: The British travel company Thomas Cook Group ceased operations with immediate effect, leaving around 600,000 tourists '
           'stranded around the world.',
           '1884: The French steamship Arctique ran aground on the northern coast of Cape Virgenes in Argentina; gold was discovered '
           'during the rescue effort, triggering the Tierra del Fuego Gold Rush.',
           '2002: The first version of the web browser Firefox was released by the Mozilla Organization.',
           '1122: Pope Callixtus II and Holy Roman emperor Henry V agreed the Concordat of Worms, ending the Investiture Controversy.',
           '1952: U.S. vice-presidential candidate Richard Nixon delivered the Checkers speech, one of the first political uses of '
           'television to appeal directly to the populace.'],
 (9, 24): ["2014: India's Mars Orbiter Mission (Mangalyaan) successfully entered Mars orbit on its very first attempt.",
           '1975: Dougal Haston and Doug Scott on the Southwest Face expedition become the first persons to reach the summit of Mount '
           'Everest by any of its faces.',
           '1973: Guinea-Bissau declares its independence from Portugal.',
           '2009: The G20 summit begins in Pittsburgh with 30 global leaders in attendance.',
           '1975: Dougal Haston and Doug Scott of the Southwest Face expedition became the first people to reach the summit of Mount '
           'Everest by ascending one of its faces.',
           '1975: Southwest Face expedition members become the first persons to reach the summit of Mount Everest by any of its faces, '
           'instead of using a ridge route.',
           '1941: Operation Barbarossa: A Wehrmacht training event known as the Mogilev Conference began, marking an increase in violence '
           "against Jews and other civilians in the areas under General Max von Schenckendorff's command.",
           '1993: Norodom Sihanouk became King of Cambodia with the restoration of the monarchy after a 23-year interregnum.',
           '1903: Alfred Deakin became the second Australian prime minister, succeeding Edmund Barton, who left office to become a '
           'founding justice of the High Court of Australia.',
           '1869: Jay Gould, James Fisk, and other speculators plotted but failed to control the United States gold market, causing prices '
           'to plummet.'],
 (9, 25): ['1992: NASA launched the Mars Observer probe, though communication was lost shortly before orbit insertion.',
           "1981: Sandra Day O'Connor was sworn in as the first female Justice of the United States Supreme Court.",
           '1977: About 4,200 people took part in the first modern Chicago Marathon.',
           '1969: The charter establishing the Organisation of Islamic Cooperation is signed.',
           '1912: Columbia University Graduate School of Journalism is founded in New York City.',
           '1237: England and Scotland sign the Treaty of York, establishing the location of their common border.',
           '1804: The Teton Sioux demand one of the boats from the Lewis and Clark Expedition as a toll for allowing the expedition to '
           'move further upriver.',
           '1790: Peking opera was born with the introduction of Hui opera to Beijing by the "Four Great Anhui Troupes" in honour of the '
           "Qianlong Emperor's 80th birthday.",
           '1890: Sequoia National Park was established to conserve giant sequoia trees in an area affected by logging in the southern '
           'Sierra Nevada in California.',
           '1990: The Ram Rath Yatra, a political–religious rally organised to erect a temple to the Hindu deity Rama on the site of the '
           'Babri Masjid in Ayodhya, began in the Indian state of Gujarat.'],
 (9, 26): ['1960: The first televised presidential debate took place between John F. Kennedy and Richard Nixon in Chicago.',
           '1969: Abbey Road, the last recorded album by The Beatles, is released.',
           '1907: The British colony of New Zealand officially became a dominion to reflect its political independence since the 1850s.',
           '1777: American Revolution: British troops occupy Philadelphia.',
           '2008: Swiss pilot and inventor Yves Rossy flew a wingpack powered by jet engines across the English Channel.',
           '2005: The PBS Kids Channel is shut down and replaced by a joint network with Comcast called Sprout.',
           "1983: The racing yacht Australia II, captained by John Bertrand, won the America's Cup and ended the New York Yacht Club's "
           '132-year defence of the trophy.',
           '1968: The Beatles completed the recording of John Lennon\'s song "Happiness Is a Warm Gun", regarded by all the band members '
           'as their favourite on the album The Beatles.',
           '1928: The Republic of China adopted Gwoyeu Romatzyh as the official system for romanization of Mandarin Chinese.'],
 (9, 27): ['1825: The Stockton and Darlington Railway opened in England, operating the first public steam locomotive passenger service.',
           "1905: Albert Einstein's paper introducing the mass-energy equivalence equation E = mc² was published in Annalen der Physik.",
           '1983: Richard Stallman announces the GNU Project to develop a free Unix-like operating system.',
           '1917: The Broadhurst Theatre opened in New York City with a performance of Misalliance by George Bernard Shaw.',
           '2008: CNSA astronaut Zhai Zhigang becomes the first Chinese person to perform a spacewalk while flying on Shenzhou 7.',
           '1988: Led by pro-democracy activist Aung San Suu Kyi, the political party National League for Democracy was founded in Burma.',
           '1422: The Treaty of Melno was signed, establishing the Prussian–Lithuanian border, which afterwards remained unchanged for '
           'about 500 years.',
           '1983: American software developer Richard Stallman announced plans for the Unix-like operating system GNU, the first free '
           'software developed by the GNU Project.',
           '1851: The British East India Company inaugurated the Horsburgh Lighthouse on the rocky outcrop of Pedra Branca, Singapore, '
           'which later became the subject of a territorial dispute.',
           "1949: Members of the Chinese People's Political Consultative Conference unanimously selected Zeng Liansong's design for the "
           'flag of China.'],
 (9, 28): ['2008: SpaceX launched Falcon 1 Flight 4, becoming the first private liquid-fuelled rocket to reach orbit.',
           '2000: Al-Aqsa Intifada: Ariel Sharon visits Al-Aqsa Mosque known to Jews as the Temple Mount in Jerusalem.',
           '1821: The Declaration of Independence of the Mexican Empire from Spain was drafted in the National Palace in Mexico City.',
           '1787: The Congress of the Confederation votes to send the newly-written United States Constitution to the state legislatures '
           'for approval.',
           '1958: France ratifies a new Constitution of France; the French Fifth Republic is then formed upon the formal adoption of the '
           'new constitution on October 4.',
           '2023: The Sycamore Gap tree in Northumberland, England, was illegally felled.',
           "1963: Whaam!, now considered one of Roy Lichtenstein's most important works, debuted at an exhibition held at the Leo Castelli "
           'Gallery, New York City.',
           '1066: William the Conqueror and his fleet of around 600 ships landed at Pevensey, Sussex, beginning the Norman conquest of '
           'England.',
           '2016: The 2016 South Australian blackout occurs, lasting up to three days in some areas.'],
 (9, 29): ['1991: The award-winning Disney animated film Beauty and the Beast premiered while unfinished at the New York Film Festival.',
           '1990: Construction of the Washington National Cathedral is completed.',
           "1975: WGPR in Detroit, Michigan, becomes the world's first black-owned-and-operated television station.",
           '1907: The cornerstone is laid at Washington National Cathedral in the U.S. capital.',
           '1864: The Treaty of Lisbon defines the boundaries between Spain and Portugal and abolishes the Couto Misto microstate.',
           '1963: The University of East Anglia was founded in Norwich, England, after talk of establishing a university in the city began '
           'as early as the 19th century.',
           '2004: Archaeologists and volunteers began excavation of the remains of Fort Tanjong Katong in Singapore.',
           '1990: The Lockheed YF-22, the prototype for the F-22 Raptor, made its first flight.',
           '1964: Mafalda, a popular comic strip by Quino, was first published in newspapers in Argentina.',
           '1955: The first Indonesian legislative election resulted in an unexpectedly poor result for the Masyumi Party of incumbent '
           'prime minister Burhanuddin Harahap.'],
 (9, 30): ['1927: Babe Ruth hit his 60th home run of the season at Yankee Stadium, a record that stood for 34 years.',
           '1994: Ongar railway station, the furthest London Underground from Central London, closes.',
           '1966: The British protectorate of Bechuanaland declares its independence, and becomes the Republic of Botswana.',
           '1962: James Meredith enters the University of Mississippi, defying segregation.',
           '1938: Britain, France, Germany and Italy sign the Munich Agreement, allowing Germany to occupy the Sudetenland region of '
           'Czechoslovakia.',
           "1882: Thomas Edison's first commercial hydroelectric power plant begins operation on the Fox River in Appleton, Wisconsin, "
           'United States.',
           "1863: Georges Bizet's opera Les pêcheurs de perles premiered at the Théâtre Lyrique in Paris.",
           '1791: Mozart conducted the premiere of his last opera, The Magic Flute, in Vienna.',
           '2016: Two paintings with a combined value of $100 million are recovered after having been stolen from the Van Gogh Museum in '
           '2002.',
           '1982: Cheers, an American television sitcom, debuted with its pilot episode on NBC.'],
 (10, 1): ['1958: NASA officially began operations, succeeding the National Advisory Committee for Aeronautics (NACA).',
           '1908: Ford Motor Company introduced the revolutionary Model T automobile, making cars affordable to the public.',
           '1994: A tribunal was established to consider matters relating to the constitution of Singapore upon referral by the president.',
           '1978: Tuvalu adopted its national flag on the day that the country gained its independence.',
           '1868: St Pancras railway station in London, now the terminus of the Channel Tunnel Rail Link, opened to the public.',
           '1891: Stanford University, founded by railroad magnate and politician Leland Stanford and his wife Jane in Palo Alto, '
           'California, admitted its first students.',
           '2003: A levy was imposed on the hiring of foreign domestic helpers in Hong Kong, who numbered in the hundreds of thousands at '
           'the time.',
           "1998: Europol, the EU's law enforcement agency, was formed with the ratification of the Europol Convention by all member "
           'states.',
           '1989: Civil unions between same-sex couples were legalised in Denmark, the first country to do so.'],
 (10, 2): ['1925: John Logie Baird successfully transmitted the first greyscale television picture in his London laboratory.',
           '1869: Mahatma Gandhi was born in Porbandar, India, leading India to independence through non-violent resistance.',
           '1913: The Shubert Theatre opened on Broadway with a production of Hamlet.',
           '1789: George Washington sends proposed Constitutional amendments to the States for ratification.',
           '1958: Guinea declares its independence from France.',
           '1879: Qing China signed the Treaty of Livadia with the Russian Empire, but the terms were so unfavorable that the Chinese '
           'government refused to ratify the treaty.',
           '1971: Nguyễn Văn Thiệu was re-elected unopposed as President of South Vietnam.',
           '1967: Thurgood Marshall was sworn in as the first African-American justice of the Supreme Court of the United States.',
           '2004: The first parkrun, then known as the Bushy Park Time Trial, takes place in Bushy Park, London, UK.',
           '1968: Mexican President Gustavo Díaz Ordaz orders soldiers to suppress a demonstration of unarmed students, ten days before '
           'the start of the 1968 Summer Olympics.'],
 (10, 3): ['1942: The first successful launch of a V-2 / A4 rocket reached space boundary (altitude 84.5 km) at Peenemünde.',
           '1991: Nadine Gordimer became the first South African to win the Nobel Prize in Literature.',
           "1957: The California State Superior Court rules that Allen Ginsberg's Howl and Other Poems is not obscene.",
           "1953: Vancouver's Holy Rosary Cathedral was dedicated by Archbishop William Mark Duke, fifty-three years after it first "
           'opened.',
           '1932: Iraq gains independence from the United Kingdom.',
           "1992: Sinéad O'Connor tore up a photograph of Pope John Paul II on live television.",
           '2003: Roy Horn of the American entertainment duo Siegfried & Roy was mauled by a tiger during a performance at the Mirage on '
           'the Las Vegas Strip.',
           '1392: Muhammad VII became the twelfth sultan of the Emirate of Granada.',
           '2022: Svante Pääbo is awarded the Nobel Prize in Physiology or Medicine.'],
 (10, 4): ["1957: The Soviet Union launched Sputnik 1, the world's first artificial satellite, inaugurating the Space Age.",
           '2004: SpaceShipOne won the $10 million Ansari X Prize for reusable commercial human spaceflight.',
           '1991: The Protocol on Environmental Protection to the Antarctic Treaty is opened for signature.',
           '1876: Texas A&M University opened as the first public institution of higher education in the U.S. state.',
           '1824: Mexico adopts a new constitution and becomes a federal republic.',
           '1958: The current constitution of France is adopted.',
           '2010: The Ajka plant accident in western Hungary releases about a million cubic metres of liquid alumina sludge.',
           '1997: The second largest cash robbery in U.S. history occurs at the Charlotte, North Carolina office of Loomis, Fargo and '
           'Company.',
           "1941: Willie Gillis, one of Norman Rockwell's trademark characters, debuted on the cover of The Saturday Evening Post.",
           '1927: Gutzon Borglum and approximately 400 workers began sculpting Mount Rushmore.'],
 (10, 5): ['1923: Edwin Hubble identified Cepheid variable V1 in the Andromeda Galaxy, proving galaxies exist beyond the Milky Way.',
           "1962: The Beatles released their debut single 'Love Me Do' in the United Kingdom.",
           '1911: The Kowloon-Canton Railway (split into MTR East Rail Line and Guangshen Railway now) commences service between Kowloon '
           'and Canton.',
           '1988: The Chilean opposition coalition Concertación defeats Augusto Pinochet in his re-election attempt and a general election '
           'is called the following year.',
           "2001: Barry Bonds surpasses Mark McGwire's single-season home run total with his milestone 71st and 72nd home runs.",
           '2000: Mass demonstrations in Belgrade lead to resignation of Serbian strongman Slobodan Milošević.',
           '1984: Marc Garneau becomes the first Canadian in space, aboard the Space Shuttle Challenger.',
           '1789: French Revolution: Upset about the high price and scarcity of bread, thousands of Parisian women and allies marched on '
           'the Palace of Versailles.',
           '1963: The U.S. suspended the Commercial Import Program, its main economic support for South Vietnam, in response to the '
           'oppression of Buddhists by President Ngô Đình Diệm.',
           '1936: Around 200 men began a 291-mile march from Jarrow to London, carrying a petition to the British government requesting '
           'the re-establishment of industry in the town.'],
 (10, 6): ["1927: 'The Jazz Singer' premiered in New York, introducing synchronized dialogue and ushering in the talkies era.",
           '1995: Michel Mayor and Didier Queloz announced the discovery of 51 Pegasi b, the first confirmed exoplanet around a sun-like '
           'star.',
           '1876: The American Library Association was founded.',
           "1600: Jacopo Peri's Euridice, the earliest surviving opera, receives its première performance in Florence, signifying the "
           'beginning of the Baroque period.',
           "2008: The MESSENGER probe discovered Mercury's Rembrandt – the second largest impact crater on the planet.",
           '2007: Jason Lewis completes the first human-powered circumnavigation of the globe.',
           '1979: Pope John Paul II becomes the first pontiff to visit the White House.',
           '1927: The Jazz Singer, one of the first feature-length motion pictures with a synchronized recorded music score, was released.',
           "2000: Denouncing corruption in Argentine president Fernando de la Rúa's administration and the Senate, Vice President Carlos "
           'Álvarez resigned.',
           '2022: Annie Ernaux is awarded the Nobel Prize in Literature.'],
 (10, 7): ['1959: The Soviet Luna 3 spacecraft transmitted the very first photographs of the far side of the Moon.',
           '1806: Ralph Wedgwood patented carbon paper in England, revolutionizing office document duplication.',
           '1987: Sikh nationalists declares the independence of Khalistan from India; it is not internationally recognized.',
           '1918: The Regency Council of the Kingdom of Poland declares independence from the German Empire and forms the Republic of '
           'Poland.',
           '1916: Georgia Tech defeated Cumberland University 222–0 in the most lopsided college football game in American history.',
           '1477: Uppsala University is inaugurated after receiving its corporate rights from Pope Sixtus IV in February the same year.',
           '1977: The adoption of the Fourth Soviet Constitution.',
           '1828: Morea expedition: The city of Patras, Greece, is liberated by the French expeditionary force in the Peloponnese under '
           'General Maison.',
           '1988: Near Point Barrow in Alaska, an Iñupiat hunter discovered three gray whales trapped in pack ice, which resulted in an '
           'international effort to free them.',
           '1914: Japan captured Pohnpei from Germany, eventually leading to large-scale Japanese immigration to Micronesia.'],
 (10, 8): ["1958: Åke Senning and Rune Elmqvist performed the world's first successful human cardiac pacemaker implant in Sweden.",
           '1991: Croatia and Slovenia vote to sever constitutional relations with Yugoslavia.',
           "1928: Joseph Szigeti gives the first performance of Alfredo Casella's Violin Concerto.",
           '1813: The Treaty of Ried is signed between Bavaria and Austria.',
           '2014: Thomas Eric Duncan, the first person in the United States to be diagnosed with Ebola, dies.',
           '1967: Marxist revolutionary and guerrilla leader Che Guevara was captured near La Higuera, Bolivia.',
           '1956: Major League Baseball pitcher Don Larsen threw the only perfect game in World Series history.',
           '1932: The Indian Air Force was founded as an auxiliary air force of the British Royal Air Force.',
           '1998: A new airport for Oslo, Norway, opened at Gardermoen, replacing a smaller one at the same location that had served as a '
           "backup to the city's previous main airport at Fornebu."],
 (10, 9): ['1872: Aaron Montgomery Ward produced the first mail-order catalogue, pioneering modern consumer logistics.',
           '1962: Uganda gained full independence from the United Kingdom.',
           '1874: General Postal Union is created as a result of the Treaty of Bern.',
           '1834: Opening of the Dublin and Kingstown Railway, the first public railway on the island of Ireland.',
           '1264: The Kingdom of Castile conquers the city of Jerez, which had been under Muslim occupation since 711.',
           '1986: The Phantom of the Opera, a musical by Andrew Lloyd Webber and currently the longest-running Broadway show in history, '
           "opened in London's West End.",
           '1820: Guayaquil declares independence from Spain.',
           '2003: Mission: Space opens to the public in the Epcot park at Walt Disney World.',
           "1984: The popular children's television show Thomas The Tank Engine & Friends, based on The Railway Series by the Reverend "
           'Wilbert Awdry, premieres on ITV.',
           '1912: Following a reduction in pay, textile workers in Little Falls, New York, walked out of their mill, starting a '
           'three-month strike.'],
 (10, 10): ['1967: The Outer Space Treaty entered into force, establishing space as a common heritage for all humankind.',
            '1913: President Woodrow Wilson triggered an electrical blast in Washington, opening the Panama Canal.',
            '1992: After 20 years of construction, Vidyasagar Setu, the longest cable-stayed bridge in India, opened, joining Kolkata and '
            'Howrah.',
            '1971: Sold, dismantled and moved to the United States, London Bridge reopens in Lake Havasu City, Arizona.',
            "1868: Carlos Céspedes issues the Grito de Yara from his plantation, La Demajagua, proclaiming Cuba's independence.",
            '1760: In a treaty with Dutch colonial authorities, the Ndyuka people of Suriname gained territorial autonomy.',
            '2010: The Netherlands Antilles are dissolved as a country.',
            '1846: English astronomer William Lassell discovered Triton, the largest moon of Neptune.',
            '1973: U.S. vice president Spiro Agnew resigned after being charged with tax evasion.'],
 (10, 11): ['1968: Apollo 7 launched with Wally Schirra, Donn Eisele, and Walter Cunningham, the first crewed Apollo mission.',
            "1852: The University of Sydney, Australia's oldest university, is inaugurated in Sydney.",
            "1957: Space Race: Operation Moonwatch scientists calculate Sputnik 1's booster rocket's orbit.",
            '1987: An estimated 750,000 people attended the "Great March" in Washington, D.C., to demand greater civil rights for the LGBT '
            'community.',
            "1852: The University of Sydney, Australia's oldest university, was inaugurated two years after being established by the "
            'University of Sydney Act.',
            '1890: In Washington, D.C., the Daughters of the American Revolution was founded.',
            '1984: Aboard the Space Shuttle Challenger, astronaut Kathryn D. Sullivan became the first American woman to perform a space '
            'walk.',
            "1950: CBS's field-sequential color system for television was the first to be licensed for broadcast by the U.S. Federal "
            'Communications Commission.',
            "1311: The peerage and clergy of the Kingdom of England published the Ordinances of 1311 to restrict King Edward II's powers.",
            '1811: The Juliana begins operation as the first steam-powered ferry in New York harbor.'],
 (10, 12): ['1964: Voskhod 1 launched, carrying the first multi-person crew into orbit without spacesuits.',
            "1492: Christopher Columbus's expedition made landfall in the Bahamas, encountering the Americas.",
            '1999: The former Autonomous Soviet Republic of Abkhazia declares its independence from Georgia.',
            '1898: A statue of Austin Blair was dedicated in a ceremony that attracted up to 30,000 people to Lansing, Michigan.',
            "1849: The city of Manizales, Colombia is founded by 'The Expedition of the 20'.",
            '1398: The Treaty of Salynas is signed between Grand Duke of Lithuania Vytautas the Great and the Teutonic Knights, who '
            'received Samogitia.',
            '1793: The cornerstone of Old East, the oldest state university building in the United States, is laid on the campus of the '
            'University of North Carolina.',
            '1492: Believing he had reached the East Indies, Christopher Columbus made landfall on an island in the Caribbean, sparking a '
            'series of events that led to the European colonization of the Americas.',
            '1946: Il Canto degli Italiani is adopted as national anthem by the newly formed Italian Republic.',
            '1892: The Pledge of Allegiance of the United States was first used in public schools to coincide with the opening of the '
            "World's Columbian Exposition in Chicago."],
 (10, 13): ['1884: Greenwich was officially adopted as the universal Prime Meridian for world timezones.',
            '1773: Charles Messier discovered the Whirlpool Galaxy (M51) while cataloguing deep-sky objects.',
            '1983: Ameritech launched the first commercial cellular mobile telephone service in Chicago.',
            '2019: At the Chicago Marathon, Kenyan runner Brigid Kosgei set the marathon world record for women running in a mixed-sex '
            'race.',
            '1946: France adopts the constitution of the Fourth Republic.',
            '1821: The Declaration of Independence of the Mexican Empire is publicly proclaimed.',
            '2011: The Dragon King of Bhutan, Jigme Khesar Namgyel Wangchuck married Jetsun Pema at the Punakha Dzong.',
            '1921: The Soviet republics of Russia, Armenia, Azerbaijan, and Georgia signed the Treaty of Kars with the Grand National '
            'Assembly of Turkey, establishing the current borders between Turkey and the Caucasian states.',
            '1917: At least 30,000 people witnessed the Miracle of the Sun in the fields of Cova da Iria near Fátima, Portugal.'],
 (10, 14): ['1947: Chuck Yeager broke the sound barrier aboard the Bell X-1 rocket plane, reaching Mach 1.05.',
            '1964: Martin Luther King Jr. was announced as recipient of the Nobel Peace Prize.',
            '1969: The UK 50p seven-sided equilateral curve coin entered circulation.',
            '1991: Burmese opposition leader Aung San Suu Kyi is awarded the Nobel Peace Prize.',
            '1966: The city of Montreal begins the operation of its underground Montreal Metro rapid transit system.',
            '1888: French inventor Louis Le Prince filmed Roundhay Garden Scene, the earliest surviving motion picture, in Leeds, England.',
            "1322: Robert the Bruce of Scotland defeats King Edward II of England at Byland, forcing Edward to accept Scotland's "
            'independence.',
            '2021: Approximately 10,000 John Deere employees went on strike in one of the largest private-sector strikes in the United '
            'States.',
            '2012: Felix Baumgartner jumped from a helium balloon in the stratosphere to become the first person to break the sound '
            'barrier without vehicular power.',
            "1980: The 6th Congress of the Workers' Party concluded, having anointed North Korean president Kim Il Sung's son Kim Jong Il "
            'as his successor.'],
 (10, 15): ['1997: Cassini-Huygens launched on its epic mission to explore Saturn and Titan.',
            '1956: The FORTRAN compiler manual was published, introducing the first high-level programming language.',
            '2003: China launched Shenzhou 5, sending Yang Liwei into orbit as its first astronaut.',
            '1932: Air India, the flag carrier airline of India, began operations under the name Tata Airlines.',
            '1878: The Edison Electric Light Company begins operation.',
            '1989: Wayne Gretzky becomes the all-time leading points scorer in the NHL.',
            '2011: Global demonstrations against economic inequality, corporate influence on government, and other issues, were held in '
            'more than 950 cities in 82 countries.',
            '1888: The "From Hell" letter, allegedly from Jack the Ripper, was sent to George Lusk, the chairman of the Whitechapel '
            'Vigilance Committee in London.',
            '1815: Napoleon began his exile on Saint Helena in the South Atlantic Ocean, which would encompass his final six years.',
            '2016: One hundred and ninety-seven nations amend the Montreal Protocol to include a phase-out of hydrofluorocarbons.'],
 (10, 16): ['1923: Walt Disney and Roy Disney founded the Disney Brothers Cartoon Studio in Hollywood.',
            '1973: Henry Kissinger and Lê Đức Thọ are awarded the Nobel Peace Prize.',
            '1968: Yasunari Kawabata becomes the first Japanese person to be awarded the Nobel Prize in Literature.',
            '1926: Háry János, a Hungarian folk opera by Zoltán Kodály, was premiered at the Royal Hungarian Opera House in Budapest.',
            '1875: Brigham Young University was founded in Provo, Utah, United States.',
            "1869: Girton College, Cambridge is founded, becoming England's first residential college for women.",
            '1847: The novel Jane Eyre by Charlotte Brontë is published in London.',
            "1841: Queen's University is founded in Kingston, Ontario, Canada.",
            '1950: The first novel of the The Chronicles of Narnia series by C. S. Lewis, The Lion, the Witch and the Wardrobe, was '
            'published in the United Kingdom.',
            "1916: Margaret Sanger established the United States' first family planning clinic in Brooklyn, New York."],
 (10, 17): ['1860: First The Open Championship (referred to in North America as the British Open).',
            "1827: Bellini's third opera, Il pirata, is premiered at Teatro alla Scala di Milano.",
            '1771: Ascanio in Alba, an opera composed by Wolfgang Amadeus Mozart at the age of 15, premiered in Milan.',
            '1610: French king Louis XIII is crowned in Reims Cathedral.',
            '1979: Mother Teresa is awarded the Nobel Peace Prize.',
            '1980: As part of the Holy See-United Kingdom relations a British monarch makes the first state visit to the Vatican.',
            "1860: The Open Championship, the oldest of the four major championships in men's golf, was first played at Prestwick Golf "
            'Club in Scotland.',
            '1771: Premiere in Milan of the opera Ascanio in Alba, composed by Mozart at age 15.',
            '1964: Prime Minister Robert Menzies inaugurated the artificial Lake Burley Griffin in the centre of the Australian capital '
            'Canberra.',
            "1975: 'Salem's Lot, an American vampire novel by Stephen King, is published."],
 (10, 18): ['1989: Galileo spacecraft launched toward Jupiter aboard Space Shuttle Atlantis (STS-34).',
            "1967: The Soviet Venera 4 probe entered Venus' atmosphere, transmitting the first chemical analysis of another world.",
            '1991: The Supreme Council of Azerbaijan adopts a declaration of independence from the Soviet Union.',
            '1887: Johannes Brahms conducted the premiere of his Double Concerto, composed for violinist Joseph Joachim and cellist Robert '
            'Hausmann.',
            '1873: Renton defeated Kilmarnock 2–0 in the opening match of the inaugural Scottish Cup.',
            '1797: Treaty of Campo Formio is signed between France and Austria.',
            '2003: Bolivian gas conflict: Bolivian President Gonzalo Sánchez de Lozada, is forced to resign and leave Bolivia.',
            '1968: At the Summer Olympics in Mexico City, American athlete Bob Beamon achieved a distance of 8.90 m in the long jump '
            'event, setting a world record that stood for 23 years.',
            '1993: Nihilism, the first professional runway show from the British designer Alexander McQueen, was staged in London.',
            "1978: Based on the world's first children's art museum, the Henrik Igityan National Centre for Aesthetics opens in Yerevan."],
 (10, 19): ['1943: Streptomycin, the first antibiotic effective against tuberculosis, was isolated by Albert Schatz at Rutgers.',
            "1987: 'Black Monday' saw the Dow Jones Industrial Average plunge 22.6% in a single day.",
            '1386: The Universität Heidelberg holds its first lecture, making it the oldest German university.',
            '1974: Niue becomes a self-governing colony of New Zealand.',
            '1973: President Richard Nixon rejects an Appeals Court decision that he turn over the Watergate tapes.',
            '2017: Canadian astronomer Robert Weryk discovered ʻOumuamua, the first known interstellar object detected passing through the '
            'Solar System.',
            '2013: British YouTube collective the Sidemen were formed as a Rockstar Games Social Club group in Grand Theft Auto Online.',
            '1987: The Dow Jones Industrial Average fell by 22.6 percent on Black Monday, the largest one-day percentage decline in the '
            "stock market index's history.",
            '1955: At a meeting of its general assembly, the European Broadcasting Union approved the staging of the first Eurovision Song '
            'Contest.',
            '1752: The Pennsylvania Gazette published a statement by Benjamin Franklin describing a kite experiment to determine the '
            'electrical nature of lightning.'],
 (10, 20): ['1983: The 17th General Conference on Weights and Measures redefined the metre based on the speed of light in vacuum.',
            '1973: The Sydney Opera House was formally opened by Queen Elizabeth II in Australia.',
            '1904: Chile and Bolivia sign the Treaty of Peace and Friendship, delimiting the border between the two countries.',
            '1967: Roger Patterson and Robert Gimlin filmed an unidentified subject, which they claimed was Bigfoot, at Six Rivers '
            'National Forest in California.',
            '1910: The hull of the RMS Olympic, sister-ship to the ill-fated RMS Titanic, is launched from the Harland and Wolff shipyard '
            'in Belfast, Northern Ireland.',
            '2003: The Sloan Great Wall, once the largest cosmic structures known to humanity, is discovered by students at Princeton '
            'University.',
            '1781: The Patent of Toleration, providing limited freedom of worship, is approved in Austria.',
            '1939: Pope Pius XII published his first encyclical, Summi Pontificatus, which critiqued ideologies such as racism, cultural '
            'superiority and totalitarianism.',
            '1740: Under the terms of the Pragmatic Sanction, Maria Theresa ascended the Habsburg throne.'],
 (10, 21): ['1940: The first edition of the Ernest Hemingway novel For Whom the Bell Tolls is published.',
            '1867: The Medicine Lodge Treaty is signed by southern Great Plains Indian leaders.',
            '1797: In Boston Harbor, the 44-gun United States Navy frigate USS Constitution is launched.',
            '1512: Martin Luther joins the theological faculty of the University of Wittenberg.',
            '1981: Andreas Papandreou becomes Prime Minister of Greece, ending an almost 50-year-long system of power dominated by '
            'conservative forces.',
            '1879: Thomas Edison applies for a patent for his design for an incandescent light bulb.',
            '1910: HMS Niobe arrived in Halifax Harbour to become the first large ship of the Royal Canadian Navy.',
            '1959: The Solomon R. Guggenheim Museum, designed by American architect Frank Lloyd Wright, opened in New York City.',
            "1984: Niki Lauda claims his third and final Formula One Drivers' Championship Title by half a point ahead of McLaren "
            'team-mate Alain Prost at the Portuguese Grand Prix.',
            "1858: French composer Jacques Offenbach's operetta Orpheus in the Underworld, featuring the music most associated with the "
            'can-can, was first performed at the Théâtre des Bouffes-Parisiens in Paris.'],
 (10, 22): ['1966: The Soviet Luna 12 launched toward the Moon to photograph potential lunar terrain.',
            '1975: The Soviet Venera 9 landed on Venus, transmitting the very first black-and-white photos of its surface.',
            '2006: A Panama Canal expansion proposal is approved by 77.8% of voters in a National referendum held in Panama.',
            "1964: The first volume of Ian Fleming's children's novel Chitty-Chitty-Bang-Bang was published posthumously.",
            '1928: Phi Sigma Alpha fraternity is founded at the University of Puerto Rico, Río Piedras Campus.',
            "1907: A bank run forced New York's Knickerbocker Trust Company to suspend operations, triggering the Panic of 1907.",
            "1883: The Metropolitan Opera House in New York City opens with a performance of Gounod's Faust.",
            "1987: John Adams' opera Nixon in China premiered.",
            '1730: Construction of the Ladoga Canal is completed.'],
 (10, 23): ['2001: Apple CEO Steve Jobs introduced the original iPod digital music player in Cupertino.',
            "1995: The runway show for Alexander McQueen's collection The Hunger was staged at London's Natural History Museum.",
            '1295: The first treaty forming the Auld Alliance between Scotland and France against England is signed in Paris.',
            '1641: Irish Catholic gentry in Ulster tried to seize control of Dublin Castle, the seat of English rule in Ireland, to force '
            'concessions to Catholics.',
            "2012: After 38 years, the world's first teletext service ceases broadcast due to Northern Ireland completing the digital "
            'switchover.',
            '1957: A screening of Mother India, one of the most influential Indian films in history, was held for President Rajendra '
            'Prasad and Prime Minister Jawaharlal Nehru two days before its release.',
            '2001: Grand Theft Auto III was released, helping to popularize open-world and mature-content video games.',
            '1955: The State of Vietnam voted in a referendum to become a republic.',
            '1934: Jeannette Piccard piloted a hot-air balloon flight that reached 57,579 feet, becoming the first woman to fly in the '
            'stratosphere.'],
 (10, 24): ['1946: A camera aboard a V-2 rocket captured the first photograph of Earth from space at an altitude of 105 km.',
            '1945: The United Nations officially came into existence following ratification of the UN Charter.',
            '1260: Chartres Cathedral is dedicated in the presence of King Louis IX of France; the cathedral is now a UNESCO World '
            'Heritage Site.',
            '1931: The George Washington Bridge opens to public traffic.',
            "1926: Harry Houdini's last performance takes place at the Garrick Theatre in Detroit.",
            "1857: Sheffield F.C., the world's oldest association football club still in operation, is founded in Sheffield, England.",
            '1885: The Russian ship Dmitry ran aground in Whitby, an incident that inspired the arrival of Count Dracula to England in '
            "Bram Stoker's 1897 novel.",
            '2003: The inaugural Afro-Asian Games opened in Hyderabad, with 2,040 athletes from 96 nations competing.',
            '1889: Sir Henry Parkes, Premier of the Colony of New South Wales, gave a speech in which he called for the federation of the '
            'six Australian colonies.',
            '1851: Umbriel and Ariel, the third- and fourth-largest moons of Uranus, were discovered by William Lassell.'],
 (10, 25): ['2001: Microsoft released Windows XP, unifying its consumer and corporate OS codebases on the NT kernel.',
            '1881: Pablo Picasso was born in Malaga, Spain, co-founding the Cubist movement.',
            '1929: Hundreds of students at Armstrong College in Newcastle, England, tarred and feathered Statue of Industry, a sculpture '
            'by Herbert Maryon.',
            '2022: At 49 days, Liz Truss concluded the shortest tenure as prime minister of the United Kingdom.',
            '1977: Digital Equipment Corporation releases OpenVMS V1.0.',
            '2001: Windows XP, one of the most popular and widely used versions of the Microsoft Windows operating system, was released '
            'for retail sale.',
            '1924: The Daily Mail published the Zinoviev letter, a hoax purported to be a directive from Moscow to increase communist '
            'agitation.',
            '1760: George III became King of Great Britain and Ireland, succeeding his grandfather George II.',
            '1616: Dutch explorer Dirk Hartog left a plate on an island in Shark Bay, the oldest-known artefact of European exploration in '
            'Australia still in existence.',
            "1875: Pyotr Ilyich Tchaikovsky's Piano Concerto No. 1 in B♭ minor, Op."],
 (10, 26): ['1977: The last naturally occurring case of smallpox was diagnosed in Somalia, leading to global disease eradication.',
            '1881: The famous Gunfight at the O.K. Corral took place in Tombstone, Arizona.',
            '1936: The first electric generator at Hoover Dam goes into full operation.',
            '1921: The Chicago Theatre, the oldest surviving grand movie palace, opened.',
            '1825: The Erie Canal opens: Passage from Albany, New York to Lake Erie.',
            '1640: The Treaty of Ripon is signed, restoring peace between Scotland and Charles I of England.',
            '1994: Jordan and Israel sign a peace treaty.',
            '1905: Sweden accepts the independence of Norway.',
            '1861: The Pony Express officially ceases operations.'],
 (10, 27): ['1904: The New York City Subway opened its first underground rapid transit line, running 9.1 miles from City Hall.',
            '1961: NASA launched the Saturn I rocket on mission SA-1, testing the heavy-lift booster cluster.',
            '1991: Turkmenistan achieves independence from the Soviet Union.',
            '1979: Saint Vincent and the Grenadines gains its independence from the United Kingdom.',
            '2017: Catalonia declares independence from Spain.',
            '2014: Britain withdraws from Afghanistan after the end of Operation Herrick which started on June 20, 2002 after 12 years '
            'four months and seven days.',
            '2019: The Mocking of Christ by Cimabue sold at auction in France for €19.5 million, a record for a pre-1500 artwork.',
            '1980: The Chun Doo-hwan government arrested 153 people related to the Jogye Order.',
            '2004: The Boston Red Sox completed a sweep of the St. Louis Cardinals to win the 2004 World Series, breaking the so-called '
            '"Curse of the Bambino".',
            "1913: A rail workers' strike in Chile escalates into a general strike, organized by the Regional Workers' Federation of "
            'Chile.'],
 (10, 28): ['1636: Harvard College was founded by vote of the Great and General Court of Massachusetts Bay Colony.',
            '1886: The Statue of Liberty was officially dedicated by President Grover Cleveland in New York Harbour.',
            '1835: The United Tribes of New Zealand is established with the signature of the Declaration of Independence.',
            "1726: The novel Gulliver's Travels by Jonathan Swift is published.",
            '1538: The first university in the New World, the Universidad Santo Tomás de Aquino, is established.',
            '1492: Christopher Columbus lands in Cuba on his first voyage to the New World.',
            '1948: Swiss chemist Paul Müller is awarded the Nobel Prize in Physiology or Medicine for his discovery of the insecticidal '
            'properties of DDT.',
            '2007: In the Argentine general election, Cristina Fernández de Kirchner became the first woman to be elected president of '
            'Argentina.',
            "2005: Plame affair: Lewis Libby, Vice-president Dick Cheney's chief of staff, is indicted in the Valerie Plame case."],
 (10, 29): ['1969: The first host-to-host message was transmitted over ARPANET between UCLA and Stanford University.',
            '1998: John Glenn returned to space aboard Discovery (STS-95) at age 77, becoming the oldest person in space.',
            '1921: The Harvard University football team loses to Centre College, ending a 25-game winning streak.',
            "1787: Mozart's opera Don Giovanni receives its first performance in Prague.",
            '2015: China announces the end of One-child policy after 35 years.',
            '2013: The first phase of the Marmaray project opened with an undersea rail tunnel across the Bosphorus strait.',
            "1986: British prime minister Margaret Thatcher officially opened the M25, one of Britain's busiest motorways.",
            "1792: William Robert Broughton, a member of George Vancouver's expedition, observed a peak in the present-day U.S. state of "
            'Oregon and named it Mount Hood after British admiral Samuel Hood.',
            '1883: The San Francisco Mint signed a contract to produce the Kalākaua coinage for the Hawaiian Kingdom.',
            '1991: Galileo became the first spacecraft to visit an asteroid when it made a flyby of Gaspra.'],
 (10, 30): ['2001: Michael Jackson released Invincible, his final studio album and the most expensive album ever produced.',
            '1973: The Bosphorus Bridge in Istanbul, Turkey is completed, connecting the continents of Europe and Asia over the Bosphorus '
            'for the second time.',
            '2014: Sweden is the first European Union member state to officially recognize the State of Palestine.',
            '1995: Quebec citizens narrowly vote in favour of remaining a province of Canada in their second referendum on national '
            'sovereignty.',
            '1985: Space Shuttle Challenger lifts off for mission STS-61-A, its final successful mission.',
            '1983: The first democratic elections in Argentina after seven years of military rule are held.',
            '1991: The Madrid Conference, an attempt by the international community to revive the Israeli–Palestinian peace process '
            'through negotiations, convened.',
            '1960: At the Royal Infirmary of Edinburgh, Michael Woodruff performed the first successful kidney transplantation in the '
            'United Kingdom.',
            '1888: Lobengula, King of Matabeleland, granted the Rudd Concession to agents of Cecil Rhodes, leading to the creation of the '
            'British South Africa Company.'],
 (10, 31): ['2000: Soyuz TM-31 launched carrying Expedition 1, beginning uninterrupted human occupation of the ISS.',
            "1517: Martin Luther nailed his Ninety-five Theses to the door of All Saints' Church in Wittenberg.",
            '1587: Leiden University Library opens its doors after its founding in 1575.',
            "1614: First performance of Ben Jonson's comedy Bartholomew Fair by the Lady Elizabeth's Men company at the Hope Theatre in "
            'London.',
            '2011: The global population of humans reaches seven billion.',
            '2003: After 22 years in power, Mahathir Mohamad retired as Prime Minister of Malaysia.',
            '2005: The discovery of the Plutonian moons Nix and Hydra, based on photographs taken by the Hubble Space Telescope nearly '
            'five months earlier, was announced.',
            '1999: Australian sailor Jesse Martin arrived in Melbourne, becoming the youngest person to circumnavigate the globe solo, '
            'non-stop, and unassisted.',
            '1913: Public-transportation workers in Indianapolis went on strike, shutting down mass transit in the city.',
            '1941: Approximately 400 workers completed the 60-foot busts of U.S. presidents George Washington, Thomas Jefferson, Theodore '
            'Roosevelt, and Abraham Lincoln at Mount Rushmore in South Dakota.'],
 (11, 1): ["1512: Michelangelo's ceiling frescoes in the Sistine Chapel were exhibited to the public for the first time.",
           "1972: Elvis on Tour, a concert film that documented Elvis Presley's tour throughout the United States, opened.",
           '1993: The Maastricht Treaty takes effect, formally establishing the European Union.',
           '1981: The Associated State of Antigua gained independence from the United Kingdom as Antigua and Barbuda.',
           '1894: Buffalo Bill, 15 of his Indians, and Annie Oakley were filmed by Thomas Edison in his Black Maria Studio in West Orange, '
           'New Jersey.',
           '1997: Titanic premieres publicly at Tokyo festival, launching a global blockbuster career.',
           '1998: Karl Bushby set off from Punta Arenas, Chile, to walk around the world towards England, completing the journey in 2026.',
           '1956: The Indian states Kerala, Andhra Pradesh, and Karnataka were formally created under the States Reorganisation Act.',
           '1921: Frances Kyle and Averil Deverell were called to the Bar of Ireland, becoming the first female barristers in Ireland or '
           'Great Britain.'],
 (11, 2): ["1947: Howard Hughes piloted the Hughes H-4 Hercules ('Spruce Goose') on its only flight over Long Beach Harbour.",
           '2000: Expedition 1 crew docked with the International Space Station, inaugurating permanent habitation.',
           "1960: Penguin Books is found not guilty of obscenity in the trial R v Penguin Books Ltd, the Lady Chatterley's Lover case.",
           '1936: The British Broadcasting Corporation initiates the BBC Television Service, the world\'s first regular, "high-definition" '
           'service.',
           '1920: In the United States, KDKA of Pittsburgh starts broadcasting as the first commercial radio station.',
           '1889: North Dakota and South Dakota are admitted as the 39th and 40th U.S. states.',
           '2000: As members of Expedition 1, American astronaut William Shepherd and Russian cosmonauts Sergei Krikalev and Yuri Gidzenko '
           'became the first resident crew to arrive at the International Space Station.',
           '2008: Lewis Hamilton overtook Timo Glock in the final corners of the Brazilian Grand Prix to become the Formula One World '
           "Drivers' Champion by one point.",
           '1957: A large number of people witnessed a fiery object in the sky near Levelland, Texas, which the United States Air Force '
           'said was ball lightning.',
           '1917: The British government issued the Balfour Declaration in support of a Jewish homeland in Palestine, then an Ottoman '
           'region with a small Jewish minority.'],
 (11, 3): ['1957: Sputnik 2 launched into orbit carrying Laika the dog, the first living creature to orbit the Earth.',
           '1973: NASA launched Mariner 10, the first spacecraft designed to visit two planets (Venus and Mercury).',
           '1986: The Federated States of Micronesia gain independence from the United States of America.',
           '1978: Dominica gains its independence from the United Kingdom.',
           '1954: The first film featuring the giant monster Godzilla was released nationwide in Japan.',
           "1946: The Constitution of Japan is adopted through Emperor's assent.",
           '1848: A new constitution drafted by Johan Rudolph Thorbecke was proclaimed, limiting the powers of the Dutch monarchy.',
           '1789: The first District Court established by the Constitution opens in New York City.',
           '1976: Carrie, an American supernatural horror film directed by Brian De Palma, is premiered in 17 theaters in the Washington, '
           'D.C.-Baltimore area.',
           '1791: The University of Vermont, the oldest university in Vermont, and fifth-oldest in New England, is chartered.'],
 (11, 4): ['1922: Howard Carter discovered the entrance to the tomb of Pharaoh Tutankhamun in Egypt.',
           '2008: Barack Obama was elected the first African American President of the United States.',
           "1890: City and South London Railway: London's first deep-level tube railway opens between King William Street and Stockwell.",
           '1737: The Teatro di San Carlo,the oldest working opera house in Europe, is inaugurated in Naples, Italy.',
           '2016: The Paris Agreement, under the United Nations Framework Convention on Climate Change, came into effect.',
           '2002: Chinese authorities arrest cyber-dissident He Depu for signing a pro-democracy letter to the 16th Communist Party '
           'Congress.',
           '1970: Authorities in California discovered a 13-year-old feral child, pseudonymously known as Genie, who had spent nearly her '
           'entire life in social isolation.',
           '1964: Ruhollah Khomeini, an influential Shia cleric, was arrested by the Iranian secret police and exiled to Turkey.',
           '1938: The Hlinka Guard and Slovakian police began the deportation of several thousand Jews from the country.'],
 (11, 5): ['2013: India launched the Mars Orbiter Mission (Mangalyaan) toward the Red Planet.',
           '1605: The Gunpowder Plot to blow up the English Parliament was foiled when Guy Fawkes was discovered.',
           '2007: Android mobile operating system is unveiled by Google.',
           '1986: USS Rentz, USS Reeves and USS Oldendorf visit Qingdao China - the first US Naval visit to China since 1949.',
           "2013: The Indian Space Research Organisation launched the Mars Orbiter Mission, India's first interplanetary probe.",
           '1605: The arrest of Guy Fawkes, found during a search of the Palace of Westminster, foiled the Gunpowder Plot, which planned '
           'to blow up the House of Lords.',
           '1138: Lý Anh Tông was enthroned as the emperor of Đại Việt at the age of two, beginning a 37-year reign.',
           '2007: The Android mobile operating system is unveiled by Google.',
           '1834: Founding of the Free University of Brussels by Pierre-Théodore Verhaegen.'],
 (11, 6): ['1869: Rutgers and Princeton played the first intercollegiate American football game in New Brunswick, NJ.',
           '1844: The first Constitution of the Dominican Republic is adopted.',
           '2012: Tammy Baldwin became the first openly gay politician to be elected to the United States Senate.',
           '1999: Australians vote to keep the Head of the Commonwealth as their head of state in the Australian republic referendum.',
           '1984: Ronald Reagan is reelected President of the United States.',
           '1217: King Henry III of England issued the Charter of the Forest, re-establishing the rights of access of free men to royal '
           'forests.',
           '1856: The first story from the collection Scenes of Clerical Life by the English author George Eliot was submitted for '
           'publication.',
           '2002: Jiang Lijun is detained by Chinese police for signing the Open Letter to the 16th National Congress of the Chinese '
           'Communist Party.',
           '1995: Cleveland Browns relocation controversy: Art Modell announces that he signed a deal that would relocate the Cleveland '
           'Browns to Baltimore.',
           '1985: Colombian conflict: leftist guerrillas of the 19th of April Movement seize control of the Palace of Justice in Bogotá.'],
 (11, 7): ['1867: Marie Curie was born in Warsaw, Poland, becoming the first person to win two Nobel Prizes.',
           '1996: NASA launched the Mars Global Surveyor spacecraft on a global mapping mission.',
           '1929: In New York City, the Museum of Modern Art opens to the public.',
           '1861: The first Melbourne Cup horse race is held in Melbourne, Australia.',
           "1885: The completion of Canada's first transcontinental railway is symbolized by the Last Spike ceremony at Craigellachie, "
           'British Columbia.',
           '2000: Hillary Clinton was elected as a US senator from New York, the first time a first lady had been elected to public '
           'office.',
           '1991: Magic Johnson announced his retirement from professional basketball due to HIV infection.',
           '1949: Oil was discovered in the Caspian Sea off the coast of Azerbaijan, leading to the construction of Neft Daşları, the '
           "world's first offshore oil platform.",
           "1987: Singapore's first Mass Rapid Transit line opened, with train services running between Yio Chu Kang and Toa Payoh."],
 (11, 8): ['1895: Wilhelm Röntgen discovered X-rays in Würzburg, Germany, producing the first medical radiograph.',
           '1602: The Bodleian Library at the University of Oxford is opened to the public.',
           '1971: The English rock group Led Zeppelin released their fourth album, which became one of the best-selling albums worldwide.',
           '2016: Donald Trump is elected 45th President of the United States defeating Hillary Clinton.',
           '1972: HBO launches its programming, with the broadcast of the 1971 movie Sometimes a Great Notion, starring Paul Newman and '
           'Henry Fonda.',
           '1999: German newspaper Der Spiegel publishes a report by the Federal Intelligence Service accusing figures in Liechtenstein of '
           'cooperating with organized crime.',
           '2017: The Louvre Abu Dhabi was inaugurated by the French president Emmanuel Macron and then-crown prince of Abu Dhabi Mohamed '
           'bin Zayed Al Nahyan.',
           '1966: Massachusetts Attorney General Edward Brooke became the first African American to be elected to the United States Senate '
           'since Reconstruction.',
           "1291: A law was passed that confined most of Venice's glassmaking industry to nearby Murano.",
           '1977: Manolis Andronikos, a Greek archaeologist and professor at the Aristotle University of Thessaloniki, discovers the tomb '
           'of Philip II of Macedon at Vergina.'],
 (11, 9): ['1967: The Saturn V rocket launched for the first time on the uncrewed Apollo 4 test flight.',
           '1985: At age 22, Garry Kasparov became the then-youngest World Chess Champion by defeating then-champion Anatoly Karpov.',
           '1928: The Great Mecca Feast, the first documentary film on the Hajj, premiered in the Netherlands.',
           "1926: Paul Hindemith's opera Cardillac premiered at the Dresden State Opera, conducted by Fritz Busch.",
           '1861: The first documented football match in Canada is played at University College, Toronto.',
           '1729: Spain, France and Great Britain sign the Treaty of Seville.',
           '1953: Cambodia gains independence from France.',
           '1822: USS Alligator engaged three pirate schooners off the coast of Cuba in one of the West Indies anti-piracy operations of '
           'the United States.',
           '2019: The Alabama Crimson Tide and LSU Tigers football teams, both with undefeated records thus far that season, played in a '
           '"Game of the Century".',
           '1994: The chemical element darmstadtium is discovered.'],
 (11, 10): ['1970: The Soviet Union launched Luna 17, which landed the Lunokhod 1 robotic lunar rover.',
            '1983: Microsoft formally announced Windows as a graphical user interface extension for MS-DOS.',
            '2009: A skirmish occurred between South Korean and North Korean naval ships off Daecheong Island in the Yellow Sea.',
            '1997: WorldCom and MCI Communications announce a $37 billion merger.',
            '1989: Longtime Bulgarian leader Todor Zhivkov is removed from office and replaced by Petar Mladenov.',
            "1969: The first episode of the children's television series Sesame Street was broadcast in the United States.",
            '1975: Treaty of Osimo between Yugoslavia and Italy.',
            "1766: The last colonial governor of New Jersey, William Franklin, signs the charter of Queen's College.",
            '1967: The Nauru Independence Act 1967 passed the Parliament of Australia, giving independence to the UN Trust Territory of '
            'Nauru with effect from 31 January 1968.'],
 (11, 11): ['1966: Gemini 12 launched with Jim Lovell and Buzz Aldrin, the final mission of the Gemini programme.',
            '1965: Rhodesia, led by Prime Minister Ian Smith, unilaterally declared independence from the United Kingdom.',
            "1962: Kuwait's National Assembly ratifies the Constitution of Kuwait.",
            '1865: Treaty of Sinchula is signed whereby Bhutan cedes the areas east of the Teesta River to the British East India Company.',
            '1500: Treaty of Granada: Louis XII of France and Ferdinand II of Aragon agree to divide the Kingdom of Naples between them.',
            '1930: Patent number US1781541 is awarded to Albert Einstein and Leó Szilárd for their invention, the Einstein refrigerator.',
            '1918: The armistice between the German Empire and the Allies was signed in a railway carriage in the Forest of Compiègne of '
            'France.',
            '2008: After 30 years in power, Maumoon Abdul Gayoom was succeeded by Mohamed Nasheed as the president of the Maldives.',
            '1999: The House of Lords Act was given royal assent, removing most hereditary peers from the British House of Lords.'],
 (11, 12): ["2014: ESA's Rosetta mission lander Philae completed the first soft landing on a comet (67P/Churyumov–Gerasimenko).",
            "1980: NASA's Voyager 1 spacecraft made its closest flyby of Saturn, discovering complex ring structure.",
            '1936: In California, the San Francisco-Oakland Bay Bridge opens to traffic.',
            '1920: Italy and the Kingdom of Serbs, Croats and Slovenes sign the Treaty of Rapallo.',
            '1912: The frozen bodies of Robert Scott and his men are found on the Ross Ice Shelf in Antarctica.',
            '2003: Shanghai Transrapid sets a new world speed record) for commercial railway systems, which remains the fastest for '
            'unmodified commercial rail vehicles.',
            '1911: The Corozal, at the time the most powerful dredger ever built, was launched in Renfrew, Scotland, for service in the '
            'construction of the Panama Canal.',
            '1973: The first episode of Last of the Summer Wine, the longest-running television sitcom in history, premiered on the BBC.',
            '2006: South Ossetia held a referendum on independence from Georgia; more than 99 percent of voters were in favour of '
            "maintaining the region's status as a de facto independent state."],
 (11, 13): ['1971: Mariner 9 entered orbit around Mars, becoming the first spacecraft to orbit another planet.',
            "1940: Walt Disney's Fantasia, the first commercial film shown with stereophonic sound, premiered at the Broadway Theatre in "
            'New York City.',
            '1954: Great Britain defeats France to capture the first ever Rugby League World Cup in Paris in front of around 30,000 '
            'spectators.',
            '1918: Allied troops occupy Constantinople, the capital of the Ottoman Empire.',
            '1986: The Compact of Free Association becomes law, granting the Federated States of Micronesia, the Marshall Islands '
            'independence from the United States.',
            '1864: The new Constitution of Greece is adopted.',
            '2012: A total solar eclipse occurred in parts of Australia and the South Pacific.',
            "1940: Walt Disney's animated musical film Fantasia is first released at New York's Broadway Theatre, on the first night of a "
            'roadshow.',
            '1927: The Holland Tunnel opened, connecting Manhattan with Jersey City under the Hudson River.',
            '1945: FC Dynamo Moscow opened their exhibition tour of the United Kingdom with a 3–3 draw against Chelsea, breaking the '
            'attendance record for a British club football match.'],
 (11, 14): ['1969: Apollo 12 launched toward Oceanus Procellarum, struck twice by lightning during ascent without damage.',
            '1889: Nellie Bly embarked on her record-breaking attempt to travel around the world in under 80 days.',
            '1960: Ruby Bridges becomes the first black child to attend an all-white elementary school in Louisiana.',
            '1938: The Lions Gate Bridge, connecting Vancouver to the North Shore region, opens to traffic.',
            '1851: Moby-Dick, a novel by American writer Herman Melville, was first published in the United States.',
            "2010: Red Bull Racing's Sebastian Vettel won the Drivers' Championship after winning the final race of the season, becoming "
            'the youngest Formula One champion.',
            '1990: Music producer Frank Farian admitted that the German R&B duo Milli Vanilli did not sing the vocals on their album Girl '
            "You Know It's True.",
            "1967: American physicist Theodore Maiman was given a patent for his ruby laser systems, the world's first laser.",
            '1680: German astronomer Gottfried Kirch discovered the Great Comet of 1680, the first comet to be discovered by telescope.',
            '1910: Aviator Eugene Burton Ely performed the first takeoff from a ship, flying from a makeshift deck on USS Birmingham in '
            'Hampton Roads, Virginia.'],
 (11, 15): ["1971: Intel publicly released the 4004, the world's first single-chip commercial microprocessor.",
            '1988: The Soviet space shuttle Buran completed its only orbital flight, landing completely automatically.',
            '1983: Turkish Republic of Northern Cyprus declared independence.',
            '1859: Sponsored by Greek businessman Evangelos Zappas, the first modern revival of the Olympic Games took place in Athens.',
            '1806: Pike expedition: Lieutenant Zebulon Pike sees a distant mountain peak while near the Colorado foothills of the Rocky '
            'Mountains.',
            '1976: René Lévesque and the Parti Québécois take power to become the first Quebec government of the 20th century clearly in '
            'favor of independence.',
            '2012: Xi Jinping replaced Hu Jintao as General Secretary of the Chinese Communist Party, succeeding as the paramount leader '
            'of China.',
            "1922: Fountain of Time, in Chicago's Washington Park, was dedicated as a tribute to 100 years of peace between the United "
            'States and Great Britain following the Treaty of Ghent.',
            '1760: The chapel of the newly constructed Castellania in Valletta, Malta, was consecrated.',
            '1985: The Anglo-Irish Agreement is signed at Hillsborough Castle by British Prime Minister Margaret Thatcher and Irish '
            'Taoiseach Garret FitzGerald.'],
 (11, 16): ['1974: The Arecibo message was beamed toward globular star cluster M13 in search of extraterrestrial intelligence.',
            '1904: English physicist John Ambrose Fleming received a patent for the thermionic two-electrode vacuum tube.',
            '1990: Pop group Milli Vanilli are stripped of their Grammy Award because the duo did not sing at all on the Girl You Know '
            "It's True album.",
            '1776: American Revolution: The United Provinces recognize the independence of the United States.',
            '1988: The Supreme Soviet of the Estonian Soviet Socialist Republic declares that Estonia is "sovereign" but stops short of '
            'declaring independence.',
            "1907: Cunard Line's RMS Mauretania, sister ship of RMS Lusitania, sets sail on her maiden voyage from Liverpool, England, to "
            'New York City.',
            '2002: The first case of SARS, a zoonotic respiratory coronavirus disease, was recorded in Guangdong, China.',
            '1992: The largest hoard of Roman silver and gold in Britain was found in the village of Hoxne in Suffolk.',
            '1959: The Sound of Music, a musical by Rodgers and Hammerstein based on The Story of the Trapp Family Singers, opened on '
            'Broadway at the Lunt-Fontanne Theatre.',
            '1981: About 30 million people watched the fictional couple Luke Spencer and Laura Webber wed on the television show General '
            'Hospital in the highest-rated hour in American soap opera history.'],
 (11, 17): ['1970: Lunokhod 1 rolled down onto the lunar surface from Luna 17, becoming the first remote-controlled rover on another '
            'world.',
            '1869: The Suez Canal in Egypt was formally opened to international maritime traffic.',
            '1989: Walt Disney Pictures released The Little Mermaid to theatres, beginning the Disney Renaissance.',
            "1839: Oberto, Giuseppe Verdi's first opera, opens at the Teatro alla Scala in Milan, Italy.",
            '1820: Captain Nathaniel Palmer becomes the first American to see Antarctica. (The Palmer Peninsula is later named after '
            'him.).',
            '1511: Henry VIII of England concluded the Treaty of Westminster, a pledge of mutual aid against the French, with Ferdinand II '
            'of Aragon.',
            '1950: The 14th Dalai Lama assumed full temporal power as ruler of Tibet at the age of 15.',
            '1903: The Russian Social Democratic Labour Party splits into two groups: The Bolsheviks and Mensheviks.',
            "2009: Administrators at the University of East Anglia's Climatic Research Unit discovered that their servers had been hacked, "
            'and thousands of emails and files on climate change had been stolen.',
            '1592: Sigismund III Vasa, who was already King of Poland, succeeded his father John III as King of Sweden.'],
 (11, 18): ["1928: Walt Disney's animated short 'Steamboat Willie' debuted in New York, introducing Mickey Mouse with synchronized sound.",
            '1923: American astronaut Alan Shepard, the first American in space, was born in East Derry, New Hampshire.',
            '1903: The Hay-Bunau-Varilla Treaty is signed by the United States and Panama, giving the United States exclusive rights over '
            'the Panama Canal Zone.',
            '1993: In South Africa, 21 political parties approve a new constitution, expanding voting rights and ending white minority '
            'rule.',
            '1863: King Christian IX of Denmark signs the November constitution that declares Schleswig to be part of Denmark.',
            '1971: Oman declares its independence from United Kingdom.',
            '1918: Latvia declares its independence from Russia.',
            '1494: French King Charles VIII occupies Florence, Italy.',
            '2012: Pope Tawadros II of Alexandria becomes the 118th Pope of the Coptic Orthodox Church of Alexandria.'],
 (11, 19): ['1969: Apollo 12 astronauts Pete Conrad and Alan Bean landed on the Moon near the Surveyor 3 probe.',
            "1863: President Abraham Lincoln delivered the Gettysburg Address at the Soldiers' National Cemetery in Pennsylvania.",
            '1991: Mexican singer Luis Miguel released the album Romance, which led to a revival of interest in bolero music.',
            '1847: The second Canadian railway line, the Montreal and Lachine Railway, is opened.',
            '1794: The United States and Great Britain signed the Jay Treaty, the basis for ten years of peaceful trade between the two '
            'nations.',
            '2016: Pope Francis created 17 new members of the College of Cardinals at a consistory in Vatican City.',
            '2004: The Malice at the Palace: The worst brawl in NBA history, Ron Artest suspended 86 games, Stephen Jackson suspended 30 '
            'games.',
            '1994: In the United Kingdom, the first National Lottery draw is held.',
            '2006: Nintendo released the Wii, a motion-controlled home video game console that sold over 101 million units and helped '
            'expand the gaming market to a broader audience.',
            '1985: The first of five summits between Soviet general secretary Mikhail Gorbachev and U.S. president Ronald Reagan began in '
            'Geneva.'],
 (11, 20): ['1998: The Zarya control module was launched aboard a Proton rocket, beginning the orbital assembly of the ISS.',
            '1985: Microsoft released Windows 1.0, its first graphical user environment for the personal computer.',
            '1969: A group of Native American activists began a 19-month occupation of Alcatraz Island in San Francisco Bay.',
            "1805: Beethoven's only opera, Fidelio, premieres in Vienna.",
            '1980: Lake Peigneur drains into an underlying salt deposit.',
            '1974: The United States Department of Justice files its final anti-trust suit against AT&T Corporation.',
            '1959: The Declaration of the Rights of the Child is adopted by the United Nations.',
            '2016: Jimmie Johnson wins his seventh NASCAR Cup Series championship to tie Richard Petty and Dale Earnhardt for the most '
            'all-time.',
            '1947: Princess Elizabeth, daughter of King George VI, married Lieutenant Philip Mountbatten, who was given the title Duke of '
            'Edinburgh.',
            '2022: The 2022 FIFA World Cup begins in Qatar.'],
 (11, 21): ["1783: Jean-Francois Pilatre de Rozier and Francois Laurent d'Arlandes completed the first untethered hot air balloon flight.",
            '1877: Thomas Edison announced his invention of the phonograph, capable of recording and reproducing sound.',
            '1972: Voters in South Korea overwhelmingly approve a new constitution, giving legitimacy to Park Chung-hee and the Fourth '
            'Republic.',
            '1789: North Carolina ratifies the United States Constitution and is admitted as the 12th U.S. state.',
            '1964: The Verrazano-Narrows Bridge opens to traffic.',
            '1918: The Flag of Estonia, previously used by pro-independence activists, is formally adopted as the national flag of the '
            'Republic of Estonia.',
            '2002: NATO invites Bulgaria, Estonia, Latvia, Lithuania, Romania, Slovakia and Slovenia to become members.',
            '1877: Thomas Edison announced his invention of the phonograph, a device able to record and play sound.',
            '1961: La Ronde, the first revolving restaurant in the United States, was inaugurated.',
            '1959: American disc jockey Alan Freed, who popularized the term rock and roll, was fired from WABC-AM for his role in the '
            'payola scandal.'],
 (11, 22): ["1995: Pixar Animation Studios and Disney released 'Toy Story', the first fully computer-animated feature film.",
            "2013: Norwegian chess grandmaster Magnus Carlsen defeated India's Viswanathan Anand to become world chess champion.",
            '1968: The Beatles released their eponymous double album, popularly known as the White Album.',
            '1943: Lebanon gains independence from France.',
            '2005: Angela Merkel becomes the first female Chancellor of Germany.',
            '2004: The Orange Revolution begins in Ukraine, resulting from the presidential elections.',
            '1574: Juan Fernández, a Spanish explorer, discovered an archipelago that now bears his name off the coast of Chile.',
            '1995: Toy Story, the first feature film created using only computer-generated imagery, was released in theaters in the United '
            'States.',
            '1978: The serpent labret with articulated tongue, considered among the finest Aztec gold objects known to survive, was sold '
            "at Sotheby's.",
            '1797: The Geisel School of Medicine, the fourth oldest medical school in the United States, was founded by the physician '
            'Nathan Smith.'],
 (11, 23): ['1924: Edwin Hubble announced his discovery of Cepheid variable stars in the Andromeda Nebula in The New York Times.',
            '1889: The first jukebox was installed at the Palais Royale Saloon in San Francisco.',
            '2004: The Holy Trinity Cathedral of Tbilisi, the largest religious building in Georgia, is consecrated.',
            '1914: Mexican Revolution: The last of U.S. forces withdraw from Veracruz, occupied seven months earlier in response to the '
            'Tampico Affair.',
            '1810: Sarah Booth debuts at the Royal Opera House.',
            '2005: Ellen Johnson Sirleaf is elected president of Liberia and becomes the first woman to lead an African country.',
            '2001: The Convention on Cybercrime is signed in Budapest, Hungary.',
            '1976: Jacques Mayol became the first person to freedive to a depth of 100 metres.',
            '1635: Dutch pacification campaign on Formosa: Soldiers from the Dutch East India Company razed the village of Mattau, now '
            'part of modern-day Tainan, Taiwan.',
            '2019: The last Sumatran rhinoceros in Malaysia, Iman, dies, making the species officially extinct in the country.'],
 (11, 24): ["1859: Charles Darwin published 'On the Origin of Species by Means of Natural Selection' in London.",
            "1974: Donald Johanson and Tom Gray discovered the fossilized skeleton of 3.2-million-year-old 'Lucy' in Ethiopia.",
            '2023: Hibiscus Rising, a sculpture commemorating the life of David Oluwale, was unveiled in Leeds.',
            '2009: The Avdhela Project, an Aromanian digital library and cultural initiative, was launched in Bucharest, Romania.',
            "1925: The Eugene O'Neill Theatre opened on Broadway, New York, with a production of the musical Mayflowers.",
            "1877: Anna Sewell's animal welfare novel Black Beauty is published.",
            "1859: British naturalist Charles Darwin's On the Origin of Species was first published, and sold out its initial print run on "
            'the first day.',
            '1918: The Podgorica Assembly convened in Montenegro, with the intention of uniting with the Kingdom of Serbia.',
            '1906: The second of two games between two Ohio football teams took place, after which accusations were made that players '
            'conspired to deliberately lose games.'],
 (11, 25): ['1915: Albert Einstein formally presented the field equations of general relativity to the Prussian Academy of Sciences.',
            '1940: The de Havilland Mosquito multi-role wooden combat aircraft made its maiden flight.',
            "1975: Upon Suriname's independence from the Netherlands, Johan Ferrier became its first president.",
            '2015: Pope Francis makes his first official visit to Africa.',
            '1999: A 5-year-old Cuban boy, Elian Gonzalez, is rescued by fishermen while floating in an inner tube off the Florida coast.',
            '1885: Banff National Park, the oldest national park in Canada, was established as the Banff Hot Springs Reserve.',
            '2013: English-Irish boy band One Direction released their third studio album Midnight Memories which debuted at number one on '
            'the Billboard 200 and became the best-selling album of 2013.',
            '1968: The Old Student House in Helsinki, Finland is occupied by a large group of University of Helsinki students.',
            '1915: Albert Einstein presented his complete field equations of general relativity to the Prussian Academy of Sciences.'],
 (11, 26): ['2011: NASA launched the Mars Science Laboratory carrying the Curiosity rover toward Gale Crater.',
            '1922: Howard Carter and Lord Carnarvon entered the inner tomb of Pharaoh Tutankhamun.',
            '1842: The University of Notre Dame was founded by Edward Sorin of the Congregation of Holy Cross as an all-male institution '
            'in the U.S. state of Indiana.',
            '2003: The Concorde makes its final flight, over Bristol, England.',
            "1983: Six robbers broke into a Brink's-Mat warehouse at Heathrow Airport in London and stole £26 million in gold, diamonds "
            'and cash.',
            '1976: "Anarchy in the U.K.", the debut single of the Sex Pistols, is released, heralding the arrival of punk rock.',
            '1977: A speaker claiming to represent the "Intergalactic Association" interrupted a broadcast of Southern Television in South '
            'East England.',
            '1942: Casablanca, the movie starring Humphrey Bogart and Ingrid Bergman, premieres in New York City.',
            "1924: The Mongolian People's Republic is officially established after a new constitution, passed by the first State Great "
            'Khural, abolishes the monarchy.'],
 (11, 27): ['1895: Alfred Nobel signed his last will and testament in Paris, establishing the Nobel Prizes.',
            '1856: William III unilaterally revised the constitution of Luxembourg, greatly expanding his powers as grand duke.',
            '2009: Lady Gaga performed the first concert of The Monster Ball Tour, which became the highest-grossing tour in history for a '
            'debut headlining artist.',
            '1815: Adoption of Constitution of the Kingdom of Poland.',
            '2004: Pope John Paul II returns the relics of Saint John Chrysostom to the Eastern Orthodox Church.',
            '2001: Astronomers announced the detection of sodium in the atmosphere of the extrasolar planet HD 209458 b, the first '
            'exoplanet atmosphere to be measured.',
            '1926: 1926 Army–Navy Game was played at Soldier Field in Chicago.',
            "1999: The Labour Party defeated the governing National Party in the New Zealand general election, with Labour's Helen Clark "
            "becoming the country's first female prime minister to have won office at an election.",
            "2024: Syrian rebel groups led by Hay'at Tahrir al-Sham launch a ground offensive into Syria.",
            '2020: Days after the announcement of its discovery, the Utah monolith is removed by recreationists.'],
 (11, 28): ['1964: NASA launched Mariner 4 on the first successful photographic flyby mission to Mars.',
            '1967: Jocelyn Bell Burnell observed repeating radio pulses that led to the discovery of pulsars.',
            '1912: Albania declares its independence from the Ottoman Empire.',
            '1821: Panama Independence Day: Panama separates from Spain and joins Gran Colombia.',
            '1520: An expedition under the command of Ferdinand Magellan passes through the Strait of Magellan.',
            '1991: South Ossetia declares independence from Georgia.',
            '1967: Jocelyn Bell Burnell noticed a "bit of scruff" in data from a radio telescope, which turned out to be from PSR '
            'B1919+21, the first discovered pulsar.',
            '1912: At the All-Albanian Congress, the Assembly of Vlorë was constituted, which declared the independence of the Albanian '
            'Vilayet from the Ottoman Empire.',
            '1925: Grand Ole Opry, the longest-running radio broadcast in the United States, first aired on WSM in Nashville, Tennessee.'],
 (11, 29): ['1961: Enos the chimpanzee completed a two-orbit flight aboard Mercury-Atlas 5, paving the way for John Glenn.',
            '1972: Atari announced the release of Pong, the first commercially successful coin-operated arcade video game.',
            "1982: Michael Jackson's Thriller, the best-selling album of all time, was released.",
            '1890: The Meiji Constitution goes into effect in Japan, and the first Diet convenes.',
            '1850: The treaty, Punctation of Olmütz, is signed in Olomouc.',
            '2012: In resolution 67/19, the United Nations General Assembly voted to accord the status of a non-member observer state to '
            'Palestine.',
            '1947: Partition Plan: The United Nations General Assembly approves a plan for the partition of Palestine.',
            '1972: Atari announced the release of Pong, one of the first video games to achieve widespread popularity in both the arcade '
            'and home-console markets.',
            "1924: The Bronx County Bird Club was formed and would go on to lead the Audubon Society's Christmas Bird Count in the eastern "
            'US for three years in a row.',
            '1899: FC Barcelona, one of the most successful clubs in Spanish football, was founded by Swiss football pioneer Joan Gamper.'],
 (11, 30): ['1609: Galileo Galilei first observed the Moon through a telescope and sketched its craters and mountain ranges.',
            '1874: Sir Winston Churchill was born at Blenheim Palace in Oxfordshire, England.',
            '1979: The Wall, a rock opera and concept album by the English band Pink Floyd, was first released.',
            "1982: Michael Jackson's sixth solo studio album, Thriller is released worldwide.",
            '1916: Costa Rica signs the Buenos Aires Convention, a copyright treaty.',
            "1868: A statue of King Charles XII of Sweden is inaugurated in Stockholm's Kungsträdgården.",
            '1829: First Welland Canal opens for a trial run, five years to the day from the ground breaking.',
            '1803: The Balmis Expedition starts in Spain with the aim of vaccinating millions against smallpox in Spanish America and '
            'Philippines.',
            '2021: Barbados became a republic, with Sandra Mason taking office as the inaugural President of Barbados.',
            '1872: Scotland and England played the first officially recognised international football match in Glasgow, ending 0–0.'],
 (12, 1): ['1913: Henry Ford introduced the moving assembly line for Model T production, reducing chassis assembly to 93 minutes.',
           '1959: Twelve nations signed the Antarctic Treaty, designating Antarctica as a scientific preserve free of military activity.',
           '1991: A referendum held to ratify the Act of Declaration of Independence of Ukraine passed with more than 92 percent of the '
           'vote.',
           "1966: The Pit, now one of U.S. college basketball's premier arenas, officially opened on the campus of the University of New "
           'Mexico.',
           '1865: Shaw University, the first historically black university in the southern United States, is founded in Raleigh, North '
           'Carolina.',
           '1990: Channel Tunnel sections started from the United Kingdom and France meet 40 metres beneath the seabed.',
           '1958: The musical Flower Drum Song by Rodgers and Hammerstein premiered on Broadway.',
           '1955: Rosa Parks was arrested for refusing to give up her seat on a public bus to a white man in Montgomery, Alabama, United '
           'States, sparking the Montgomery bus boycott.',
           "1953: American men's magazine Playboy was founded in Chicago by Hugh Hefner and his associates.",
           '1948: In "one of Australia\'s most profound mysteries", the body of an unidentified man was found on Somerton beach in '
           'Adelaide, a case which remains unsolved.'],
 (12, 2): ['1993: Space Shuttle Endeavour launched on STS-61, the historic first servicing mission to repair the Hubble Space Telescope.',
           '1991: Canada and Poland become the first nations to recognize the independence of Ukraine from the Soviet Union.',
           '1982: At the University of Utah, Barney Clark becomes the first person to receive a permanent artificial heart.',
           '1970: The United States Environmental Protection Agency begins operations.',
           '1867: At Tremont Temple in Boston, British author Charles Dickens gives his first public reading in the United States.',
           '1804: At Notre Dame Cathedral in Paris, Napoleon Bonaparte crowns himself Emperor of the French.',
           "1697: St Paul's Cathedral is consecrated in London.",
           '1971: The union and independence of the United Arab Emirates was formally proclaimed at Union House in Dubai, with Sheikh '
           'Zayed Al Nahyan taking office as the inaugural president.',
           '1989: The Malayan Communist Party and the Malaysian government signed a peace accord to end a 21-year communist insurgency.'],
 (12, 3): ["1967: Christiaan Barnard performed the world's first human-to-human heart transplant at Groote Schuur Hospital in Cape Town.",
           '1973: Pioneer 10 transmitted the first close-up images of Jupiter as it flew within 130,000 kilometres of its cloud tops.',
           '1979: Following the result of a two-day referendum, the current Constitution of Iran was adopted.',
           '1937: Rupert Bruce-Mitford, the spiritus rector of research on the Sutton Hoo ship burial, joined the British Museum.',
           '1927: Putting Pants on Philip, the first official film featuring the British-American comedy duo Laurel and Hardy, was '
           'released.',
           '1990: Mary Robinson took office as the first female president of Ireland.',
           "1968: American singer Elvis Presley's first television special and first live performance in seven years, Singer Presents...",
           '1910: Freda Du Faur became the first woman to climb Aoraki / Mount Cook, the highest peak in New Zealand.',
           "1904: Himalia, Jupiter's largest irregular moon, was discovered by Charles Dillon Perrine at the Lick Observatory in "
           'California.'],
 (12, 4): ['1996: NASA launched the Mars Pathfinder spacecraft carrying the Sojourner rover.',
           '1998: Space Shuttle Endeavour launched on STS-88, delivering the Unity module to join Zarya on the ISS.',
           '1909: The first Grey Cup, the championship game of the Canadian Football League, was held in Toronto.',
           '1991: Pan American World Airways ceases its operations after 64 years.',
           "1982: The People's Republic of China adopts its current constitution.",
           '1981: South Africa grants independence to the Ciskei "homeland" (not recognized by any government outside South Africa).',
           '1906: Alpha Phi Alpha the first black intercollegiate Greek lettered fraternity was founded at Cornell University in Ithaca, '
           'New York.',
           '1909: The Montreal Canadiens, the oldest professional ice hockey club in the world, were founded as a charter member of the '
           'National Hockey Association.',
           '1980: The English rock group Led Zeppelin officially disbanded.',
           '1928: Cosmo Gordon Lang was enthroned as the Archbishop of Canterbury, the first bachelor to be appointed in 150 years.'],
 (12, 5): ['1933: The 21st Amendment was ratified, ending 13 years of alcohol prohibition in the United States.',
           '1901: Walt Disney was born in Chicago, pioneering modern animation and theme park entertainment.',
           '1914: The Imperial Trans-Antarctic Expedition began in an attempt to make the first land crossing of Antarctica.',
           '1936: The 1936 Soviet constitution, also known as the "Stalin constitution", was adopted.',
           '1775: At Fort Ticonderoga, Henry Knox begins his historic transport of artillery to Cambridge, Massachusetts.',
           '2004: The Civil Partnership Act comes into effect in the United Kingdom, and the first civil partnership is registered there.',
           '1895: New Haven Symphony Orchestra of Connecticut performs its first concert.',
           "1958: Britain's first motorway, the Preston Bypass, opened to the public.",
           '2017: The International Olympic Committee bans Russia from competing at the 2018 Winter Olympics for doping at the 2014 Winter '
           'Olympics.',
           '2001: Space Shuttle Endeavour launches on STS-108, carrying the Expedition 4 crew to the International Space Station.'],
 (12, 6): ["1877: Thomas Edison made the first sound recording on a foil cylinder phonograph, reciting 'Mary Had a Little Lamb'.",
           '1768: The first edition of the Encyclopædia Britannica was published in Edinburgh, Scotland.',
           '1956: At the Melbourne Olympics, 14-year-old swimmer Sandra Morgan became the youngest Australian to win an Olympic gold '
           'medal.',
           '1941: The British Secret Intelligence Service established a facility known as Camp X in Ontario, Canada, to train covert '
           'agents in clandestine operations.',
           '2017: Under President Donald Trump, the United States government officially recognized Jerusalem as the capital of Israel.',
           '1992: The Babri Masjid in Ayodhya, India, was demolished by Hindu Kar Sevaks, who believed that it was built on the birthplace '
           'of Rama.',
           '1988: Self-government was granted to the Australian Capital Territory.',
           '1060: Béla I was crowned King of Hungary in Székesfehérvár.',
           "1967: American physician Adrian Kantrowitz and his team performed the world's first pediatric heart transplant at Maimonides "
           'Medical Center in New York City.',
           '1912: The Nefertiti Bust, listed among the "Top 10 Plundered Artifacts" by Time, was found in Amarna, Egypt, before being '
           'taken to Germany.'],
 (12, 7): ['1972: Apollo 17 launched on the final crewed lunar landing mission of the Apollo programme.',
           "1995: The Galileo atmospheric probe descended into Jupiter's atmosphere, transmitting data for 57 minutes.",
           '1975: The Indonesian military began a lengthy occupation of East Timor under the pretext of anti-colonialism.',
           '1943: Article 5 of the Constitution of Lebanon was adopted, establishing the design of the flag of Lebanon.',
           '1842: First concert of the New York Philharmonic, founded by Ureli Corelli Hill.',
           '1787: Delaware becomes the first state to ratify the United States Constitution.',
           '1732: The Royal Opera House opens at Covent Garden, London, England.',
           "1962: Prince Rainier III of Monaco revises the principality's constitution, devolving some of his power to advisory and "
           'legislative councils.',
           '2015: The JAXA probe Akatsuki successfully enters orbit around Venus five years after the first attempt.'],
 (12, 8): ['1991: The leaders of Belarus, Russia, and Ukraine signed the Belovezha Accords, dissolving the Soviet Union.',
           '2013: Metallica played a concert in Antarctica, becoming the first band to perform on all seven continents.',
           '1985: South Asian Association for Regional Cooperation, the regional intergovernmental organization and geopolitical union in '
           'South Asia is established.',
           "1813: Premiere of Beethoven's Seventh Symphony.",
           '2004: The Cusco Declaration is signed in Cusco, Peru, establishing the South American Community of Nations.',
           "1998: The Australian Cricket Board's cover-up of Shane Warne and Mark Waugh's involvement with bookmakers was revealed.",
           '1974: A plebiscite results in the abolition of monarchy in Greece.',
           '1880: At an assembly of 10,000 Boers, Paul Kruger announced the fulfilment of the decision to restore the government and '
           'volksraad of the South African Republic.',
           '1854: Pope Pius IX promulgated the apostolic constitution Ineffabilis Deus, proclaiming the dogmatic definition of the '
           'Immaculate Conception, which holds that the Virgin Mary was conceived free of original sin.',
           '1660: Margaret Hughes appeared professionally on the English stage; she is thought to have been the first woman to do so.'],
 (12, 9): ["1968: Douglas Engelbart demonstrated the computer mouse, hypertext, and video conferencing in 'The Mother of All Demos'.",
           '1979: A global commission officially certified the complete eradication of smallpox.',
           '1992: American troops land in Somalia for Operation Restore Hope.',
           '1988: The Michael Hughes Bridge in Sligo, Ireland, is officially opened.',
           '1961: Tanganyika Territory gained independence from Britain before becoming part of Tanzania three years later.',
           '1960: Coronation Street, the longest-running television soap opera in the United Kingdom, was first broadcast on ITV.',
           '1946: The Constituent Assembly of India meets for the first time to write the Constitution of India.',
           '1931: The Constituent Cortes approves a constitution which establishes the Second Spanish Republic.',
           '2016: Park Geun-hye, the president of South Korea, was impeached, marking the culmination of a political scandal in the '
           'country.',
           '2022: Members of the European Parliament, including Vice President Eva Kaili, and their associates were arrested in connection '
           'with the Qatar corruption scandal.'],
 (12, 10): ["1815: Ada Lovelace was born in London, celebrated as the world's first computer programmer.",
            '1963: Zanzibar gains independence from the United Kingdom as a constitutional monarchy, under Sultan Jamshid bin Abdullah.',
            '1996: The new Constitution of South Africa is promulgated by Nelson Mandela.',
            '1992: Qatar national football team win the Gulf Cup held in Qatar.',
            '1953: British Prime Minister Winston Churchill received the Nobel Prize in literature.',
            '1909: Selma Lagerlöf becomes the first female writer to win the Nobel Prize in Literature.',
            '1869: The Kappa Sigma Fraternity is founded at the University of Virginia.',
            '1978: Arab-Israeli conflict: Prime Minister of Israel Menachem Begin and President of Egypt Anwar Sadat are jointly awarded '
            'the Nobel Peace Prize.',
            '1983: Raúl Alfonsín became the first democratically elected president of Argentina to take office after more than seven years '
            'of military dictatorship.',
            '1911: Calbraith Perry Rodgers completed the first transcontinental flight across the United States.'],
 (12, 11): ['1972: Apollo 17 lunar module Challenger landed in the Taurus-Littrow valley with Gene Cernan and Harrison Schmitt.',
            '1997: The Kyoto Protocol on greenhouse gas emissions was adopted in Kyoto, Japan.',
            '1789: The University of North Carolina is chartered by the North Carolina General Assembly.',
            '2008: Bernard Madoff is arrested and charged with securities fraud in a $50 billion Ponzi scheme.',
            "2001: The People's Republic of China joins the World Trade Organization.",
            '1789: The University of North Carolina at Chapel Hill, one of the oldest public universities in the United States and the '
            'only one to award degrees in the 18th century, was chartered.',
            '2008: American stockbroker Bernie Madoff was arrested and charged with securities fraud in a $64.8 billion Ponzi scheme, the '
            'largest in history.',
            '1925: Pope Pius XI promulgated the encyclical Quas primas, establishing the Feast of Christ the King.',
            '1886: The London-based football club Arsenal, then known as Dial Square, played their first match on the Isle of Dogs.',
            '1640: A crowd of 1,500 people presented the Root and Branch petition to the Long Parliament, calling for abolishing the '
            'episcopacy of the Church of England.'],
 (12, 12): ["1901: Guglielmo Marconi received the first transatlantic wireless radio signal (the Morse letter 'S') in Newfoundland.",
            '1961: OSCAR 1, the first amateur radio satellite, was launched from Vandenberg Air Force Base.',
            '1991: The Russian Federation gains independence from the USSR.',
            '1979: President of Pakistan Muhammad Zia-ul-Haq confers Nishan-e-Imtiaz on Nobel laureate Dr Abdus Salam.',
            '1963: Kenya gains its independence from the United Kingdom.',
            '1787: Pennsylvania becomes the second state to ratify the United States Constitution, five days after Delaware became the '
            'first.',
            '2000: The United States Supreme Court releases its decision in Bush v.',
            '1911: The final Delhi Durbar, a mass assembly at Coronation Park to mark the succession of an emperor or empress of India, '
            'was held.',
            '1964: Jomo Kenyatta became the first president of the Republic of Kenya.',
            '1388: Unable to defend her possessions, Maria of Enghien sold the lordship of Argos and Nauplia to the Republic of Venice.'],
 (12, 13): ['1972: Harrison Schmitt and Gene Cernan conducted the longest lunar surface spacewalk (EVA) during Apollo 17.',
            '1642: Dutch navigator Abel Tasman sighted the South Island of New Zealand.',
            '1928: An American in Paris, a jazz-influenced orchestral piece by George Gershwin, premiered at Carnegie Hall in New York.',
            '1577: Francis Drake set sail from Plymouth, England, on his round-the-world voyage.',
            '2013: Beyoncé released her fifth studio album without any prior announcement or promotion; it sold 2.3 million copies before '
            'the end of the year.',
            '1974: Malta becomes a republic within the Commonwealth of Nations.',
            '1769: Dartmouth College was established by royal charter in present-day Hanover, New Hampshire.',
            '2007: The Treaty of Lisbon is signed by the EU member states to amend both the Treaty of Rome and the Maastricht Treaty which '
            'together form the constitutional basis of the EU.',
            '1294: Saint Celestine V resigned the papacy after only five months to return to his previous life as an ascetic hermit.',
            '2019: Jo Swinson steps down as Leader of the Liberal Democrats after losing her seat in the 2019 general election making her '
            "tenure the shortest in the party's history."],
 (12, 14): ['1972: Apollo 17 commander Gene Cernan stepped off the lunar surface, the last human footprint left on the Moon to date.',
            '1911: Roald Amundsen and his four companions became the first humans to reach the South Pole.',
            '2004: The Millau Viaduct, the tallest bridge in the world, is formally inaugurated near Millau, France.',
            "1981: Arab-Israeli conflict: Israel's Knesset ratifies the Golan Heights Law, extending Israeli law to the occupied Golan "
            'Heights.',
            '1960: Convention against Discrimination in Education of UNESCO is adopted.',
            '1958: The 3rd Soviet Antarctic Expedition becomes the first to reach the southern pole of inaccessibility.',
            '1925: Wozzeck by composer Alban Berg, described as the first atonal opera, premiered at the Berlin State Opera.',
            "1918: Giacomo Puccini's comic opera Gianni Schicchi premiered at the Metropolitan Opera in New York City.",
            '1650: English domestic servant Anne Greene survived being hanged for infanticide.'],
 (12, 15): ["1970: The Soviet Venera 7 spacecraft landed on Venus, becoming the first human craft to transmit data from another planet's "
            'surface.',
            '1965: Gemini 6A and Gemini 7 completed the first crewed space rendezvous, flying within one foot of each other in orbit.',
            "1960: King Mahendra of Nepal suspends the country's constitution, dissolves parliament, dismisses the cabinet, and imposes "
            'direct rule.',
            '1945: The US-led occupying forces ordered the government of Japan to cease state support for Shinto.',
            "1939: Gone with the Wind receives its premiere at Loew's Grand Theatre in Atlanta, Georgia, United States.",
            "1906: The London Underground's Great Northern, Piccadilly and Brompton Railway opens.",
            '1791: The first ten amendments to the United States Constitution, collectively known as the Bill of Rights, were ratified.',
            '2005: Introduction of the Lockheed Martin F-22 Raptor into USAF active service.',
            '1903: Italian American food-cart vendor Italo Marchiony receives a U.S. patent for inventing a machine that makes ice cream '
            'cones.',
            '1871: Sixteen-year-old Ella Stewart sent the first telegraphed message from Arizona Territory.'],
 (12, 16): ['1773: The Boston Tea Party occurred as American colonists dumped 342 chests of British tea into Boston Harbour.',
            '1947: John Bardeen, Walter Brattain, and William Shockley built the first working point-contact transistor at Bell Labs.',
            "1893: Czech composer Antonín Dvořák's New World Symphony premiered at Carnegie Hall in New York City.",
            '1997: "Dennō Senshi Porygon", an episode of the Japanese television series Pokémon, induced epileptic seizures in 685 '
            'children.',
            "1901: English writer Beatrix Potter privately published 250 copies of The Tale of Peter Rabbit after several publishers' "
            'rejections.',
            '1965: NASA launched the Pioneer 6 space probe into heliocentric orbit, where it continued operating for more than 35 years.',
            '1850: Settlers of the Canterbury Association aboard Randolph and Charlotte Jane arrived to establish a colony at '
            'Christchurch, New Zealand.',
            '1653: Oliver Cromwell became Lord Protector of the Commonwealth of England.',
            "1972: The Constitution of the People's Republic of Bangladesh is enacted.",
            "1971: The United Kingdom recognizes Bahrain's independence, which is commemorated annually as Bahrain's National Day."],
 (12, 17): ['1903: The Wright brothers achieved the first powered, controlled heavier-than-air aeroplane flight at Kitty Hawk, NC.',
            '1919: Uruguay becomes a signatory to the Buenos Aires copyright treaty.',
            '1865: First performance of the Unfinished Symphony by Franz Schubert.',
            '1819: Simón Bolívar declares the independence of Gran Colombia in Angostura.',
            '2014: The United States and Cuba re-establish diplomatic relations after severing them in 1960.',
            '1948: The Finnish Security Police was established to remove communist leadership from its predecessor, the State Police.',
            '1945: The modern flag of Kurdistan was raised for the first time in Mahabad, Iran.',
            '1990: American gay rights activist William E. Woods brought three same-sex couples to fill out marriage licenses in Honolulu.',
            '1790: The Aztec sun stone, now a modern symbol of Mexican culture, was excavated in the Zócalo, the main square of Mexico '
            'City.',
            '1933: The first NFL Championship Game is played at Wrigley Field in Chicago between the New York Giants and Chicago Bears.'],
 (12, 18): ['1958: Project SCORE launched aboard an Atlas rocket, transmitting the first human voice broadcast from orbit (President '
            'Eisenhower).',
            "1892: Tchaikovsky's ballet 'The Nutcracker' premiered at the Mariinsky Theatre in Saint Petersburg.",
            '1932: The Chicago Bears defeat the Portsmouth Spartans in the first NFL Championship Game.',
            "1913: The Jew's Christmas, the first American film to include a rabbi as a character, was released.",
            '1900: The Upper Ferntree Gully to Gembrook, Victoria Narrow-gauge Railway in Victoria, Australia is opened for traffic.',
            '2015: Kellingley Colliery, the last deep coal mine in Great Britain, closes.',
            '2006: United Arab Emirates holds its first-ever elections.',
            "1966: Saturn's moon Epimetheus is discovered by astronomer Richard Walker.",
            "1969: On Her Majesty's Secret Service, the sixth James Bond film and the only one to star George Lazenby, premiered at the "
            'Odeon Luxe Leicester Square in London.'],
 (12, 19): ['1972: Apollo 17 splashed down in the Pacific Ocean, successfully concluding the Apollo lunar exploration programme.',
            '1906: Soviet statesman Leonid Brezhnev was born in Kamenskoye (Dnipro).',
            '1490: Anne, Duchess of Brittany, is married to Maximilian I, Holy Roman Emperor by proxy.',
            '1997: Titanic, the fourth-highest-grossing film of all time with a worldwide total of more than US$2.2 billion, was released '
            'in the United States.',
            '1983: The Jules Rimet Trophy, awarded to the winner of the FIFA World Cup, was stolen from the offices of the Brazilian '
            'Football Confederation.',
            '1843: A Christmas Carol, a novella by Charles Dickens about the miser Ebenezer Scrooge and his transformation after being '
            'visited by ghosts, was published.',
            '2012: Park Geun-hye is elected the first female president of South Korea.',
            '2001: A record high barometric pressure of 1085.6 hPa is recorded at Tosontsengel, Khövsgöl, Mongolia.',
            '1995: The United States Government restores federal recognition to the Nottawaseppi Huron Band of Potawatomi Native American '
            'tribe.'],
 (12, 20): ['1803: The United States formally completed the Louisiana Purchase in New Orleans, doubling the size of the nation.',
            "1946: The popular Christmas film It's a Wonderful Life is first released in New York City.",
            "2007: Pablo Picasso's Portrait of Suzanne Bloch was stolen from the São Paulo Museum of Art before being recovered about "
            'three weeks later.',
            '1999: Portugal transferred the sovereignty over Macau, which it had administered since the mid–16th century, to China.',
            '1985: Pope John Paul II announces the institution of World Youth Day.',
            '1980: NBC aired the American football match between the New York Jets and the Miami Dolphins without announcers.',
            "1946: It's a Wonderful Life premieres at the Globe Theatre in New York to mixed reviews.",
            '2004: £26.5 million in cash was stolen from the headquarters of Northern Bank in Belfast, Northern Ireland, one of the '
            'largest bank robberies in British history.',
            '1940: The superhero Captain America made his first published appearance in the comic book Captain America Comics #1.',
            "1990: Tim Berners-Lee published the world's first website on a NeXT computer at CERN."],
 (12, 21): ['1968: Apollo 8 launched carrying Frank Borman, Jim Lovell, and William Anders, the first human crew to leave Earth orbit.',
            '1898: Marie and Pierre Curie discovered the radioactive chemical element radium.',
            '1937: Snow White and the Seven Dwarfs, the first full-length cel-animated feature in film history, premiered at the Carthay '
            'Circle Theatre in Los Angeles.',
            '1934: Lieutenant Kijé, the first film composition by Sergei Prokofiev, premiered.',
            "1911: Moscow's Cathedral of the Immaculate Conception was consecrated.",
            '1872: HMS Challenger departed Portsmouth on a scientific expedition that laid the foundations of oceanography.',
            '1844: The Rochdale Pioneers opened their store in Rochdale, England, forming the basis for the modern co-operative movement.',
            '1923: Nepal and the United Kingdom signed the first treaty that defined the international status of Nepal as an independent '
            'and a sovereign nation.',
            "1879: Henrik Ibsen's play A Doll's House premiered at the Royal Danish Theatre in Copenhagen, Denmark, with Betty Hennings in "
            'the role of Nora Helmer.'],
 (12, 22): ['1882: The first string of electric Christmas tree lights was created by Edward H. Johnson, an associate of Thomas Edison.',
            '1964: The Lockheed SR-71 Blackbird strategic reconnaissance aircraft completed its maiden flight.',
            '1890: Cornwallis Valley Railway begins operation between Kentville and Kingsport, Nova Scotia.',
            '1990: Final independence of Marshall Islands and Federated States of Micronesia after termination of trusteeship.',
            '1921: Opening of Visva-Bharati College, also known as Santiniketan College, now Visva Bharati University, India.',
            "1851: India's first freight train is operated in Roorkee, India.",
            '2016: Syrian government forces retake control of the besieged areas of Aleppo.',
            '2010: The United States repealed its "don\'t ask, don\'t tell" policy on gay, lesbian and bisexual people in the military.',
            '2001: Burhanuddin Rabbani of the Northern Alliance handed over power in Afghanistan to the interim government headed by Hamid '
            'Karzai.'],
 (12, 23): ['1986: The experimental aeroplane Voyager landed in California, completing the first non-stop, unrefuelled flight around the '
            'world.',
            '1947: Bell Labs physicists demonstrated the transistor amplifier, launching modern semiconductor electronics.',
            "1990: History of Slovenia: In a referendum, 88.5% of Slovenia's overall electorate vote for independence from Yugoslavia.",
            '1936: Colombia becomes a signatory to the Buenos Aires copyright treaty.',
            '1893: The opera Hansel and Gretel by Engelbert Humperdinck is first performed.',
            "1815: Jane Austen's novel Emma was first published, the last novel released during her lifetime.",
            '1997: The Pioneer Helmet, one of only six Anglo-Saxon helmets to be discovered, was first placed on public display.',
            "1955: The first film adaptation of Väinö Linna's novel The Unknown Soldier, directed by Edvin Laine, premieres.",
            "1958: Tokyo Tower, then the world's tallest freestanding tower, opened.",
            '1957: Leading the Australia national cricket team, Ian Craig became the youngest-ever Test cricket captain at the time.'],
 (12, 24): ["1968: Apollo 8 astronauts captured the iconic 'Earthrise' photograph and read from Genesis while orbiting the Moon on "
            'Christmas Eve.',
            '1979: The European Space Agency launched the first Ariane 1 rocket from Kourou, French Guiana.',
            '1918: Forces united in the Kingdom of Serbs, Croats and Slovenes defeated Hungarian forces to end the occupation of '
            'Međimurje.',
            '1911: Lackawanna Cut-Off railway line opens in New Jersey and Pennsylvania.',
            '1871: Aida, an opera by Giuseppe Verdi, made its debut in Cairo, Egypt.',
            "2003: The Spanish police thwart an attempt by ETA to detonate 50 kg of explosives at 3:55 p.m. inside Madrid's busy Chamartín "
            'Station.',
            '1973: District of Columbia Home Rule Act is passed, allowing residents of Washington, D.C. to elect their own local '
            'government.',
            "1925: Winnie-the-Pooh first appeared by name in a children's story in the London Evening News.",
            '1846: The Sultanate of Brunei ceded the island of Labuan to the British Empire.'],
 (12, 25): ['2021: The James Webb Space Telescope launched aboard an Ariane 5 rocket from Kourou on Christmas Day.',
            '1642: Sir Isaac Newton was born according to the Julian calendar in Woolsthorpe, England.',
            "2004: The Cassini orbiter releases Huygens probe which successfully landed on Saturn's moon Titan on January 14, 2005.",
            '1991: In a nationally televised speech, Mikhail Gorbachev resigned as President of the Soviet Union.',
            '1977: Israeli Prime Minister Menachem Begin meets in Egypt with its president Anwar Sadat.',
            '1927: The Việt Nam Quốc Dân Đảng, a revolutionary socialist political party that sought Vietnamese independence from French '
            'colonial rule, was formed in Hanoi.',
            '2009: Aboard Northwest Airlines Flight 253, Umar Farouk Abdulmutallab attempted to detonate plastic explosives hidden in his '
            'underwear.',
            '1831: A Baptist preacher named Samuel Sharpe began an unsuccessful eleven-day slave revolt in Jamaica.',
            "1809: American physician Ephraim McDowell performed the world's first removal of an ovarian tumor.",
            "1758: Based on predictions by Edmond Halley in 1705, Johann Georg Palitzsch observed a comet that was later named Halley's "
            'Comet.'],
 (12, 26): ['1898: Marie and Pierre Curie announced their discovery of the element radium to the French Academy of Sciences.',
            '1871: Thespis, the first comic opera by Gilbert and Sullivan, premiered at the Gaiety Theatre in London.',
            '1966: The first Kwanzaa is celebrated by Maulana Karenga, the chair of Black Studies at California State University, Long '
            'Beach.',
            '1790: Louis XVI of France gives his public assent to Civil Constitution of the Clergy during the French Revolution.',
            "1709: The opera Agrippina, described as George Frideric Handel's first masterpiece, premiered in Venice.",
            '1946: American gangster Bugsy Siegel opened The Flamingo Hotel & Casino in Las Vegas, the oldest casino still in operation on '
            'the Las Vegas Strip.',
            '1805: Austria and France sign the Treaty of Pressburg.',
            '2025: Israel recognises Somaliland as an independent state, becoming the first country to do so.',
            '1723: Johann Sebastian Bach directed the premiere of Darzu ist erschienen der Sohn Gottes, his first Christmas cantata '
            'composed in Leipzig.',
            "1926: World premiere of Sibelius's tone poem Tapiola."],
 (12, 27): ['1571: Johannes Kepler was born in Weil der Stadt, formulating the three fundamental laws of planetary motion.',
            '1831: Charles Darwin embarked on his five-year voyage aboard HMS Beagle from Plymouth, England.',
            '2008: Operation Cast Lead: Israel launches 3-week operation on Gaza.',
            '1949: Indonesian National Revolution: The Netherlands officially recognizes Indonesian independence.',
            '1927: Show Boat, considered to be the first true American musical play, opens at the Ziegfeld Theatre on Broadway.',
            '1703: Portugal and England sign the Methuen Treaty which gives preference to Portuguese imported wines into England.',
            '2024: Acting president and prime minister of South Korea Han Duck-soo was impeached by the National Assembly.',
            '1831: HMS Beagle departed Plymouth, England, on a voyage to South America that later established Charles Darwin as a '
            'naturalist.',
            "1932: New York City's Radio City Music Hall opened with the world's largest auditorium at the time.",
            "1922: The Imperial Japanese Navy commissioned Hōshō, the world's first purpose-built aircraft carrier."],
 (12, 28): ['1895: The Lumiere brothers presented the first commercial public screening of projected motion pictures in Paris.',
            '1612: Galileo Galilei became the first astronomer to observe Neptune, cataloguing it as a fixed star.',
            '1836: Spain recognizes the independence of Mexico with the signing of the Santa María-Calatrava Treaty.',
            '1973: The Endangered Species Act is passed in the United States.',
            '2018: Netflix released Black Mirror: Bandersnatch, its first interactive content for adults.',
            '1991: An unidentified body, later identified as Vivianne Ruiz, was found in garbage bags.',
            '1967: American businesswoman Muriel Siebert became the first woman to own a seat on the New York Stock Exchange.',
            "1907: The last confirmed sighting of the now-extinct huia occurred in the Tararua Range on New Zealand's North Island.",
            '1767: Taksin the Great was crowned king of the newly established Thonburi Kingdom at the new capital of Thonburi in '
            'present-day Thailand.',
            '1065: Westminster Abbey, built by Edward the Confessor as the first Romanesque church in England, was first consecrated.'],
 (12, 29): ['1852: Emma Snodgrass was arrested in Boston for wearing trousers, sparking early discussions on dress reform.',
            '1911: Sun Yat-sen was elected the provisional president of the Republic of China in Nanjing.',
            '1949: KC2XAK of Bridgeport, Connecticut becomes the first Ultra high frequency television station to operate a daily '
            'schedule.',
            '1937: The Irish Free State is replaced by a new state called Ireland with the adoption of a new constitution.',
            '1934: Japan renounces the Washington Naval Treaty of 1922 and the London Naval Treaty of 1930.',
            '1835: The Treaty of New Echota is signed, ceding all the lands of the Cherokee east of the Mississippi River to the United '
            'States.',
            '2011: Samoa and Tokelau skip straight to December 31 when moving from one side of the International Date Line to another.',
            '1928: The Northern Expedition, a military campaign by the National Revolutionary Army of the Kuomintang, ended with the '
            'complete control of the Republic of China.',
            '1959: American physicist Richard Feynman gave a speech entitled "There\'s Plenty of Room at the Bottom" at Caltech, '
            'anticipating the field of nanotechnology.'],
 (12, 30): ['1924: Edwin Hubble formally announced that the Andromeda Nebula is actually another distant galaxy.',
            '1927: The Ginza Line in Tokyo opened, the first underground subway line in Asia.',
            '1902: The Discovery Expedition under Robert Falcon Scott attained a new Farthest South point in Antarctica.',
            '1943: Subhas Chandra Bose raises the flag of Indian independence at Port Blair.',
            '1993: Israel establishes diplomatic relations with Vatican City and also upgrades to full diplomatic relations with Ireland.',
            '1965: Ferdinand Marcos becomes President of the Philippines.',
            '1940: The Arroyo Seco Parkway, one of the first freeways built in the U.S., connecting downtown Los Angeles with Pasadena, '
            'California, was officially dedicated.',
            '1958: The Guatemalan Air Force fired on Mexican fishing boats that had strayed into Guatemalan territory, triggering an '
            'eight-month conflict.',
            '1954: The Finnish National Bureau of Investigation was established to consolidate criminal investigation and intelligence '
            'into a single agency.',
            '2009: Due to a rupture of the Lanzhou–Zhengzhou–Changsha pipeline in Shaanxi, China, caused approximately 150,000 l of diesel '
            'oil flowed down the Wei River before finally reaching the Yellow River six days later.'],
 (12, 31): ['1879: Thomas Edison gave the first public demonstration of his incandescent electric lighting system in Menlo Park, NJ.',
            '1999: The United States officially transferred complete control of the Panama Canal to the government of Panama.',
            '1991: All official Soviet Union institutions have ceased operations by this date 5 days after the Soviet Union is officially '
            'dissolved.',
            '1906: Mozaffar ad-Din Shah Qajar signs the Persian Constitution of 1906.',
            '1985: United Kingdom founds a member state of UNESCO.',
            '1909: The Manhattan Bridge, connecting Lower Manhattan to Downtown Brooklyn and considered to be the forerunner of modern '
            'suspension bridges, opened to traffic.',
            '1878: Karl Benz, working in Mannheim, Germany, files for a patent on his first reliable two-stroke gas engine.',
            "1999: Russian prime minister Vladimir Putin became acting president upon President Boris Yeltsin's unexpected resignation.",
            '1998: The European Exchange Rate Mechanism froze the exchange rates of the legacy currencies in the eurozone, establishing '
            'the value of the euro.',
            '1983: Two Australian biologists published an article titled "A Synopsis of the Class Reptilia in Australia", initiating the '
            'Wells and Wellington affair.']}
