import pandas as pd
from bs4 import BeautifulSoup as bsoup
import os
import requests as re
import regex

#----------------------------Globals------------------------------
sharks_ice_url_prefix = "https://stats.sharksice.timetoscore.com/"

division_structure = {'div':[],
                      'div_id':[],
                      'player_stat_url':[],
                      'current_season_id':[]}

divisions_and_teams_structure = {'div':[],
                  'team_id':[],
                  'team_name':[],
                  'games_played':[],
                  'wins':[],
                  'losses':[],
                  'ties':[],
                  'ot_losses':[],
                  'points':[],
                  'streak':[],
                  'tie_breaker':[]}

web_data_map = ['team_name','games_played','wins','losses','ties','ot_losses','points','streak','tie_breaker']

#-----------------------------------------------------------------
#------temp requests.get saved as .html for vibe coding
with open("BeerLeagueAnalysis/html.html",'r') as html:
    soup = bsoup(html, 'html.parser')

    #-----parent/child data relationships in <tr> attributes of "data-parent" and "data-id"
    #-----enumerate each row just in case we need an index for any reason
    for enum, each_row in enumerate(soup.find_all('tr')):
        each_row['enumerate'] = str(enum)

        #-----Filling null data-parent attributes with 0 - this should be the schedule link <tr> as the first row and all division name <tr>s
        if each_row['data-parent'] == "":
            each_row['data-parent'] = 0

    #----grab all division names rows and their "data-id"s 
    #--------[0] == division name text
    #--------[1] == division data id
    #--------[2] == division name text row index
    division_data = [(i.text, i['data-id'], i['enumerate']) for i in soup.find_all('tr') if len(i.find_all(['td','a','th']))==1]

    #-----generate 2 tables - div, and div-team
    #-----iterate through each returned division name and "data-id" to find matching rows of relevant team data via its "data-parent"
    for each_div in division_data:

        #----Table 1 Processing - just division info
        division_structure['div'].append(each_div[0])

        div_player_stats_url = sharks_ice_url_prefix + [i.find('a')['href'] for i in soup.find_all('tr', attrs={'enumerate':int(each_div[2])+1})][0]
        div_id = regex.findall(r'&level=(\d+)', div_player_stats_url)[0]
        current_season = regex.findall(r'&season=(\d+)', div_player_stats_url)[0]

        division_structure['div_id'].append(div_id)
        division_structure['player_stat_url'].append(div_player_stats_url)
        division_structure['current_season_id'].append(current_season)


        matching_rows = soup.find_all('tr', attrs={'data-parent' : each_div[1]})

        #----matching rows includes all <tr> of team data AND table headers - omit <th> by identifying <td> rows only
        for each_row in matching_rows:

            if len(each_row.find_all('td'))==9:

                team_link = each_row.find('a')['href']
                team_id = regex.findall(r"team=(\d+)", team_link)[0]

                divisions_and_teams_structure['div'].append(each_div[0])

                divisions_and_teams_structure['team_id'].append(team_id)

                for index, each_datapoint in enumerate(each_row.find_all('td')):
                    divisions_and_teams_structure[web_data_map[index]].append(each_datapoint.text)

    
    division_data = pd.DataFrame(division_structure).fillna('')
    division_data.to_csv('BeerLeagueAnalysis/div.csv', index=False)

    divisions_and_teams_data = pd.DataFrame(divisions_and_teams_structure).fillna('')
    divisions_and_teams_data.to_csv('BeerLeagueAnalysis/divs_and_teams.csv', index=False)




    html.close

