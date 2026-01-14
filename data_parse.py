import pandas as pd
from bs4 import BeautifulSoup as bsoup
import os
import requests as re
import regex


#----------------------------Globals------------------------------
sharks_ice_url_prefix = "https://stats.sharksice.timetoscore.com/"

data_structure = {'div':[],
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

with open("BeerLeagueAnalysis/html.html",'r') as html:
    soup = bsoup(html, 'html.parser')
    for enum, each_row in enumerate(soup.find_all('tr')):
        each_row['enumerate'] = enum
        if each_row['data-parent'] == "":
            each_row['data-parent'] = 0
    #for each_table_row in soup.find_all('tr'):
        #print("0" if each_table_row['data-parent']=="" else each_table_row['data-parent'])


    division_data = [(i.text, i['data-id'], i['enumerate']) for i in soup.find_all('tr') if len(i.find_all(['td','a','th']))==1]


    for each_div in division_data:
        matching_rows = soup.find_all('tr', attrs={'data-parent' : each_div[1]})
        for each_row in matching_rows:
            

            #------------------------------------each division's data names are <th>, not <td>
            if len(each_row.find_all('td'))==9:

                team_link = each_row.find('a')['href']
                team_id = regex.findall(r"team=(\d+)", team_link)[0]

                data_structure['div'].append(each_div[0])

                data_structure['team_id'].append(team_id)

                for number, each_datapoint in enumerate(each_row.find_all('td')):
                    data_structure[web_data_map[number]].append(each_datapoint.text)

    print(pd.DataFrame(data_structure))




    html.close

