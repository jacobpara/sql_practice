import sqlite3 as lite
import csv
import re
import pandas as pd
import argparse
import collections
import json
import glob
import math
import os
import requests
import string
import sqlite3
import sys
import time
import xml


class Movie_db(object):
    def __init__(self, db_name):
        #db_name: "cs1656-public.db"
        self.con = lite.connect(db_name)
        self.cur = self.con.cursor()
    
    # Find the number of actors
    def q0(self):
        query = '''SELECT COUNT(*) FROM Actors'''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q1(self):             
        query = '''
            select distinct a.fname, a.lname 
            from Actors as a
            where exists (
                select *
                from Cast as c1
                join Movies as m1 on c1.mid = m1.mid
                where c1.aid = a.aid and m1.year between 1980 and 1990
            )
            and exists (
                select *
                from Cast as c2
                join Movies as m2 on c2.mid = m2.mid
                where c2.aid = a.aid and m2.year >= 2000
            )
            order by a.lname, a.fname ASC;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows
        

    def q2(self):
        query = '''
            --using a subquery in the WHERE clause--
            select title, year from Movies
            where year = (select year from Movies where title = 'Rogue One: A Star Wars Story')
            and 
            rank > (select rank from Movies where title = 'Rogue One: A Star Wars Story')
            order by Movies.title ASC; 
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q3(self):
        query = '''
            select a.fname, a.lname, count(distinct m.mid) as number_of_movies
            from Actors as a
            join Cast as c on a.aid = c.aid
            join Movies as m on c.mid = m.mid
            where m.title like '%Star Wars%'
            group by a.aid
            order by number_of_movies DESC, a.lname, a.fname
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows


    def q4(self):
        query = '''
            select a.fname, a.lname
            from Actors as a
            where exists (
                select * 
                from Cast as c1
                join Movies as m1 on c1.mid = m1.mid
                where c1.aid = a.aid and m1.year < 1990
            ) and not exists (
                select *
                from Cast as c2
                join Movies as m2 on c2.mid = m2.mid
                where c2.aid = a.aid and m2.year >= 1990    
            ) 
            order by a.lname, a.fname;            
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q5(self):
        query = '''
            select d.fname, d.lname, count(md.mid) as number_of_films
            from Directors as d, Movie_Director as md
            where d.did = md.did
            group by md.did
            order by number_of_films DESC, d.lname, d.fname
            Limit 10;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q6(self):
        query = '''
            WITH movie_cast_counts AS (
                SELECT m.title, COUNT(c.aid) AS cast_count
                FROM Movies AS m
                JOIN "Cast" AS c ON m.mid = c.mid
                GROUP BY m.mid, m.title
            )
            SELECT title, cast_count
            FROM movie_cast_counts
            WHERE cast_count >= (
                SELECT MIN(cast_count)
                FROM (
                    SELECT cast_count
                    FROM movie_cast_counts
                    ORDER BY cast_count DESC
                    LIMIT 10
                )
            )
            ORDER BY cast_count DESC, title;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q7(self):
        query = '''
            select m.title, count(case when a.gender = 'Male' then a.aid end) as number_of_actors, count(case when a.gender = 'Female' then a.aid end) as number_of_actresses
            from Movies as m
            join Cast as c on c.mid = m.mid
            join Actors as a on c.aid = a.aid
            group by m.mid
            having 
              count(case when a.gender = 'Male' then a.aid end) > 0 
              and 
              count(case when a.gender = 'Male' then a.aid end) > count(case when a.gender = 'Female' then a.aid end)         
            order by m.title
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q8(self):
        query = '''        
            select a.fname, a.lname, count(distinct md.did) as number_of_directors
            from Actors as a
            join Cast as c on c.aid = a.aid
            join Movie_Director as md on md.mid = c.mid
            group by a.aid
            having md.did <> a.aid and number_of_directors >= 7
            order by number_of_directors DESC
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows


    def q9(self):
        query = '''     
            select a.fname, a.lname, count(distinct m.mid) as count
            from Actors as a, Movies as m
            join "Cast" as c on a.aid = c.aid and m.mid = c.mid
            where a.fname LIKE 'B%' and m.year = (
                select min(m2.year)
                from "Cast"
                join Movies as m2 on "Cast".mid = m2.mid
                where "Cast".aid = a.aid
            )
            group by a.aid
            order by count DESC, a.fname, a.lname;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q10(self):
        query = '''
            select a.lname, m.title            
            from Actors as a
            join Cast as c on c.aid = a.aid
            join Movies as m on c.mid = m.mid
            join Movie_Director as md on m.mid = md.mid
            join Directors as d on md.did = d.did
            where c.mid = m.mid 
            and d.lname = a.lname
            and d.fname <> a.fname
            order by a.lname, m.title

        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q11(self):
        query = '''            
            select distinct a3.fname, a3.lname
            from Actors a3
            join "Cast" c3 on a3.aid = c3.aid           
            where c3.mid in (
                select distinct c2.mid
                from "Cast" c2
                where c2.aid in (
                    -- Bacon number 1 actors
                    select distinct c1.aid
                    from "Cast" c1
                    where c1.mid in (
                        -- Kevin Bacon's movies
                        select distinct c0.mid
                        from "Cast" c0
                        join Actors a0 on a0.aid = c0.aid
                        where a0.fname = 'Kevin' and a0.lname = 'Bacon'
                    )
                )
            )
            and a3.aid not in (
                -- Exclude Kevin Bacon and his direct co-actors
                select distinct c1.aid
                from "Cast" c1
                where c1.mid in (
                    select distinct c0.mid
                    from "Cast" c0
                    join Actors a0 on a0.aid = c0.aid
                    where a0.fname = 'Kevin' and a0.lname = 'Bacon'
                )
            )
            and not (a3.fname = 'Kevin' and a3.lname = 'Bacon')
            order by a3.lname, a3.fname;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q12(self):
        query = '''            
            select a.fname, a.lname, count(m.mid), avg(m.rank) as popularity
            from Actors as a, Movies as m
            join Cast as c on a.aid = c.aid and m.mid = c.mid
            GROUP BY a.aid
            ORDER BY popularity DESC
            LIMIT 20
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows


if __name__ == "__main__":
    task = Movie_db("cs1656-public.db")
    rows = task.q0()
    print(rows)
    print()
    rows = task.q1()
    print(rows)
    print()
    rows = task.q2()
    print(rows)
    print()
    rows = task.q3()
    print(rows)
    print()
    rows = task.q4()
    print(rows)
    print()
    rows = task.q5()
    print(rows)
    print()
    rows = task.q6()
    print(rows)
    print()
    rows = task.q7()
    print(rows)
    print()
    rows = task.q8()
    print(rows)
    print()
    rows = task.q9()
    print(rows)
    print()
    rows = task.q10()
    print(rows)
    print()
    rows = task.q11()
    print(rows)
    print()
    rows = task.q12()
    print(rows)
    print()



