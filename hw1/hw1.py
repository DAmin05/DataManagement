from collections import defaultdict , Counter

# ------ TASK 1: READING DATA  --------

# 1.1
def read_ratings_data(filename):
    ratingDict = defaultdict(list)

    with open(filename , 'r') as f:
        for x in f:
            name , rating , id = x.split('|')
            ratingDict[name].append(rating)

    return ratingDict

# 1.2
def read_movie_genre(filename):
    moviesGenreDict = {}

    with open(filename , 'r') as f:
        for x in f:
            genre , id , name = x.strip().split('|')
            moviesGenreDict[name] = genre

    return moviesGenreDict


# ------ TASK 2: PROCESSING DATA --------

#2.1
def create_genre_dict(moviesGenreDict):
    genreMoviesDict = defaultdict(list)

    for movies , genre in moviesGenreDict.items():
        genreMoviesDict[genre].append(movies)
    
    return genreMoviesDict


#2.2
def calculate_average_rating(ratingDict):
    calAverage = {}

    for movies , ratings in ratingDict.items():
        ratings = [float(r) for r in ratings]
        calAverage[movies] = sum(ratings)/len(ratings)

    return calAverage


# ------ TASK 3: Recommendation --------

#3.1
def get_popular_movies(averageDict , numMovies=10):
    dictTuple = averageDict.items()
    sortedTuple = sorted(dictTuple , key=lambda x:x[1] , reverse=True) #x:x[1] sorts tuple based on value of keys in dict, reverse=True sorts in descending Order
    top_movies = sortedTuple[:numMovies] #return first n items of sortedTuple
    return dict(top_movies)
    #return dict(sorted(averageDict.items() , key=lambda x:x[1] , reverse=True)[:n])

#3.2
def filter_movies(averageDict , threshold=3):
    filterDict = {}
    for movies , aveRating in averageDict.items():
        if(aveRating >= threshold):
            filterDict[movies] = aveRating
    return filterDict
    #return {movies: rating for movie , rating in averageDict >= threshold}

#3.3
def get_popular_in_genre(genre , genreMoviesDict , aveMoviesRating , n=5):
    movies = {}
    for movie in genreMoviesDict.get(genre, []):
        if movie in aveMoviesRating:
            movies[movie] = aveMoviesRating[movie]

    sorted_movies = sorted(movies.items(), key=lambda x: x[1], reverse=True)
    top_movies = dict(sorted_movies[:n])
    return top_movies
    #movies = {movie : aveMoviesRating[movie] for movie in genreMoviesDict.get(genre , []) if movie in aveMoviesRating}
    #return dict(sorted(movies.items() , key=lambda x:x[1] , reverse=True)[:n])

#3.4
def get_genre_rating(genre, movieDictGenre, movieAvgRating):
    ratings = []
    genre_movies = movieDictGenre.get(genre, [])

    for movie in genre_movies:
        if movie in movieAvgRating:
            ratings.append(movieAvgRating[movie])
    
    if ratings:
        return sum(ratings) / len(ratings)
    else:
        return 0

    #ratings = [movieAvgRating[movie] for movie in movieDictGenre.get(genre, []) if movie in movieAvgRating]
    #return sum(ratings) / len(ratings) if ratings else 0

# 3.5
def genre_popularity(genreMoviesDict, aveMoviesRating, n=5):
    genre_avg = {genre: get_genre_rating(genre, genreMoviesDict, aveMoviesRating) for genre in genreMoviesDict}
    return dict(sorted(genre_avg.items(), key=lambda x: x[1], reverse=True)[:n])


# ------ TASK 4: USER FOCUSED  --------

# 4.1
def read_user_ratings(filename):
    userRating = defaultdict(list)
    with open(filename, 'r') as file:
        for line in file:
            movie, rating, user = line.split('|')
            userRating[int(user)].append((movie, float(rating)))
    return userRating

# 4.2
def get_user_genre(userId, userMovie, movieGenre):
    if userId not in userMovie:
        return None
    
    genre_ratings = defaultdict(lambda: [0, 0])

    for movie, rating in userMovie[userId]:
        if movie in movieGenre:
            genre = movieGenre[movie]
            genre_ratings[genre][0] += rating  # Sum of ratings
            genre_ratings[genre][1] += 1       # Count of ratings

    if not genre_ratings:
        return None

    return max(genre_ratings, key=lambda genre: genre_ratings[genre][0] / genre_ratings[genre][1])

# 4.3    
def recommend_movies(userID, userMovie, movieGenre, movieAvgRating):
    if userID not in userMovie:
        return {}
    top_genre = get_user_genre(userID, userMovie, movieGenre)
    if top_genre is None:
        return {}
    watched_movies = {movie for movie, _ in userMovie[userID]}
    genre_movies = {movie: rating  for movie, rating in movieAvgRating.items() if movie in movieGenre and movieGenre[movie] == top_genre and movie not in watched_movies}
    return get_popular_movies(genre_movies, 3)


def main():
    # Sample files (update paths if needed)
    ratings_file = "rating.txt"  
    movies_file = "movies.txt"  

    # ---- TASK 1: READING DATA ----
    print("\n---- TASK 1: READING DATA ----")
    ratingDict = read_ratings_data(ratings_file)
    print("Movie Ratings Data:", ratingDict)

    moviesGenreDict = read_movie_genre(movies_file)
    print("Movie Genre Data:", moviesGenreDict)

    # ---- TASK 2: PROCESSING DATA ----
    print("\n---- TASK 2: PROCESSING DATA ----")
    genreMoviesDict = create_genre_dict(moviesGenreDict)
    print("Genre to Movies Dictionary:", genreMoviesDict)

    aveMoviesRating = calculate_average_rating(ratingDict)
    print("Average Movie Ratings:", aveMoviesRating)

    # ---- TASK 3: RECOMMENDATIONS ----
    print("\n---- TASK 3: RECOMMENDATIONS ----")

    print("\nTop 10 Popular Movies:")
    print(get_popular_movies(aveMoviesRating))

    print("\nMovies with ratings >= 3:")
    print(filter_movies(aveMoviesRating, 3))

    print("\nTop 5 Popular Movies in 'Comedy' Genre:")
    print(get_popular_in_genre("Comedy", genreMoviesDict, aveMoviesRating))

    print("\nAverage Rating of 'Action' Movies:")
    print(get_genre_rating("Action", genreMoviesDict, aveMoviesRating))

    print("\nTop 5 Popular Genres by Rating:")
    print(genre_popularity(genreMoviesDict, aveMoviesRating))

    # ---- TASK 4: USER-FOCUSED ----
    print("\n---- TASK 4: USER-FOCUSED ----")

    userRatings = read_user_ratings(ratings_file)
    print("User Ratings Data:", userRatings)

    user_id = 15  # Change to test different users
    print(f"\nUser {user_id}'s Favorite Genre:")
    print(get_user_genre(user_id, userRatings, moviesGenreDict))

    print(f"\nRecommended Movies for User {user_id}:")
    print(recommend_movies(user_id, userRatings, moviesGenreDict, aveMoviesRating))


main()
