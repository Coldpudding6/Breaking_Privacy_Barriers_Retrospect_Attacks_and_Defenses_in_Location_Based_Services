# -*- coding: utf-8 -*-
"""
Created on Sat Jan 20 15:49:55 2018

@author: SINA SHAHAM

-This code block has some of the functions and variables required for other codes
-Run this code before excuting any other code.
-Do not forget to modify the directory of the stored data (sina_df3)
-Note pygmaps is just another python file which must be stored in the directory 
where your code is; It is not a function or Library to be installed from Anaconda Prompt
"""

import os 
import os.path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
#import pygmaps
import webbrowser 
import itertools
import pickle
import random
import sys

# np.random.seed(123213)

def read_geolife_file(rootpath):
    data = []
    i=0
    traj_id=0
    data_temp1 = pd.DataFrame(index=[], columns=[])
    data_temp2 = pd.DataFrame(index=[], columns=[])
    
    for roots, dirs,files in os.walk(rootpath):#first roots is the same as rootpath
        for i in files:
            if i.endswith('.plt'):
                traj_id=traj_id+1
#                print(traj_id)
                inputfile = os.path.join(roots,i)
                print(inputfile)
                data_temp1 = pd.read_csv(inputfile, names=['Lat','Lon','Allzero','Altitude','Days','Date','Time'],delimiter=',',skiprows=6)
                data_temp1['traceid']=traj_id
                data_temp2=data_temp2.append(data_temp1,ignore_index=True)
#                print(dfc)
#                print(i)
    data_temp2.to_pickle('sina_df2.pickle')
    
def plot_user_locations(df_results, range_coordinates, zoom_map,bj_resolution):
    """
    Plot locations using pympas packages
    """

    mymap = pygmaps.maps(np.mean(range_coordinates[:2]), np.mean(range_coordinates[2:]), zoom_map)
    #mymap.setgrids(39.7627, 40.028974, 0.03, 116.182325,116.5787, 0.03)
    mymap.setgrids(range_coordinates[0], range_coordinates[1], bj_resolution[0], range_coordinates[2],range_coordinates[3], bj_resolution[1])
    j=0
    # color: e.g. red "#FF0000", Blue "#0000FF", Green "#00FF00"
    for location in df_results[['Lat', 'Lon','traceid']].values:
        mymap.addpoint(location[0], location[1], "#FF0000")
        j=j+1
        if j==500:
            break
                       
#    mymap.draw('locationMap/infering home location_%s.html')
    f = 'sina4.html'
    mymap.draw(f)
    webbrowser.open_new_tab(f) 
                       
    return True

def filter_area(df,bj_coordinates):
     
    dff=df[(df['Lat']>bj_coordinates[0])&(df['Lat']<bj_coordinates[1])&(df['Lon']>bj_coordinates[2])&(df['Lon']<bj_coordinates[3])] #目标在区域内
#    print(dff)
    return dff


#####################################
class Point(object):
    def __init__(self, latitude, longitude):
        self.lat = latitude
        self.lon = longitude
        self.gridID = 0
        self.gridCenter = list()
    def coordinate_to_gridID(self, range_coordinates, resolution):
        """
        return two new columns in dfc named gridID and gridCenter
        ：range_coordinates:list: [low_lat,high_lat,low_lon,high_lon]
        :resolution: the distance resolution [lat_res,lon_res]
        """
        range_lat = np.ceil((range_coordinates[1]-range_coordinates[0])/resolution[0])
        range_lon = np.ceil((range_coordinates[3]-range_coordinates[2])/resolution[1])
        grid_lat_index = np.floor((self.lat-range_coordinates[0])/resolution[0])
        grid_lon_index = np.floor((self.lon-range_coordinates[2])/resolution[1])
        self.gridID = range_lon*grid_lat_index + grid_lon_index
        #gridID = y*X+x

        # print(grid_lon_index)
        self.gridCenter = [range_coordinates[0] + resolution[0]*(grid_lat_index+0.5), range_coordinates[2] + resolution[1]*(grid_lon_index+0.5)]#(39 ,116)
        return True


def generate_point_grid(lat, lon, range_coordinates, resolution):
    """
    """
    point_one = Point(lat, lon)
    point_one.coordinate_to_gridID(range_coordinates, resolution)
    return point_one.gridID

def generate_point_gridCenter(lat, lon, range_coordinates, resolution):
    """
    """
    point_one = Point(lat, lon)
    point_one.coordinate_to_gridID(range_coordinates, resolution)
    return point_one.gridCenter

def generate_point_Y(lat, lon, range_coordinates, resolution):
    
    grid_lat_index = np.floor((lat-range_coordinates[0])/resolution[0])
    return grid_lat_index
      
def generate_point_X(lat, lon, range_coordinates, resolution):
    
    grid_lon_index = np.floor((lon-range_coordinates[2])/resolution[1])
    return grid_lon_index

   
class grid_generation(object):
    

    def __init__(self, grid_id,maximum_Y,maximum_X):
        self.id=grid_id
        self.input_df = pd.DataFrame(index=[], columns=[])
        self.numerical_grid = np.zeros((maximum_Y,maximum_X))
#        self.transition_grid = np.zeros((maximum_Y,maximum_X))      
#        self.edge_pass= np.zeros((maximum_Y*maximum_X,maximum_Y*maximum_X))
        self.max_Y= maximum_Y
        self.max_X= maximum_X

    def add_gridID(self, dfc, range_coordinates, resolution):
        """
        Get user's checkin data, and add the gridID and gridCenter for each row
        use the generate_point_grid() and generate_point_gridCenter() functions

        """
#        self.input_df = dfc[dfc['uid'] == self.uid]
        self.input_df = dfc
        self.input_df.loc[:, 'gridID'] = self.input_df.apply(lambda x: generate_point_grid(x['Lat'], x['Lon'], range_coordinates, resolution), axis=1)
        self.input_df.loc[:, 'gridCenter'] = self.input_df.apply(lambda x: generate_point_gridCenter(x['Lat'], x['Lon'], range_coordinates, resolution), axis=1)
        self.input_df.loc[:, 'gridY'] = self.input_df.apply(lambda x: generate_point_Y(x['Lat'], x['Lon'], range_coordinates, resolution), axis=1)
        self.input_df.loc[:, 'gridX'] = self.input_df.apply(lambda x: generate_point_X(x['Lat'], x['Lon'], range_coordinates, resolution), axis=1)

        return self.input_df    
    
    def entropy_numerical_grid(self,dfc):
        self.input_df = dfc
        temp_series = self.input_df['gridID'].value_counts()#返回的结果是一个Series数组,并降序排列，可以跟别的数组进行运算
        for i in range(temp_series.size):
            y = np.floor(temp_series.index[i]/self.max_X)
            y = int(y)
            x = temp_series.index[i]%self.max_X
            x= int(x)
            self.numerical_grid[y][x] = temp_series.iloc[i]
        return self.numerical_grid
    
#    def transition_probability_grid(self,dfc):
#        self.input_df = dfc
#        for i in range(len(self.input_df)-2):# len=55945,初始为len-1
#            if (self.input_df.iloc[i]['traceid'] == self.input_df.iloc[i + 1]['traceid']) & (self.input_df.iloc[i]['gridID'] != self.input_df.iloc[i + 1]['gridID']):            
#                 self.transition_grid[np.int(self.input_df.iloc[i+1]['gridY'])][np.int(self.input_df.iloc[i+1]['gridX'])] = self.transition_grid[np.int(self.input_df.iloc[i+1]['gridY'])][np.int(self.input_df.iloc[i+1]['gridX'])] + 1  #attention：此TP矩阵xy颠倒
#
#        transition_grid_size = np.size(self.transition_grid)
#        for i in range(np.size(self.transition_grid,0)):
#            for j in range(np.size(self.transition_grid,1)):
#                self.transition_grid[i][j] = self.transition_grid[i][j]/transition_grid_size
#                
#        return self.transition_grid
    def transition_probability_grid(self,dfc):
        self.input_df = dfc
        transition_grid_columns = self.input_df['gridID'].value_counts()        
        self.transition_grid = pd.DataFrame(transition_grid_columns, columns=transition_grid_columns)
        self.transition_grid.loc[:] = 0
        print(transition_grid.loc[:])
        print('ok_1')

        for i in range(len(self.input_df)-1):# len=55945,初始为len-1
            print('ok_{}_1'.format(i))
            if (self.input_df.iloc[i]['traceid'] == self.input_df.iloc[i + 1]['traceid']) & (self.input_df.iloc[i]['gridID'] != self.input_df.iloc[i + 1]['gridID']): 
#                print('ok_{}_2'.format(i))
#                #
#                print(self.input_df.iloc[i]['gridID'])
#                print('索引训练集OK')
#                b = self.input_df.iloc[i]['gridID']
#                c = self.transition_grid.loc[b]
#                print('索引TP行OK')
#                print(c)
#                print('索引TP行OK')
##                c = self.input_df.iloc[i]['gridID']
#                print(self.transition_grid.loc[self.input_df.iloc[i]['gridID']][self.input_df.iloc[i]+1['gridID']])
#                print('索引TP行列OK')
#                sys.exit(0)
#                print(self.transition_grid.loc[self.input_df.iloc[i]['gridID']])
                #
                self.transition_grid.loc[self.input_df.iloc[i]['gridID']][self.input_df.iloc[i+1]['gridID']] += 1 
                print('ok_{}_3'.format(i))
        for i in transition_grid_columns._index:
            if np.sum(self.transition_grid.loc[i]) == 0:
                continue
            self.transition_grid.loc[i] = self.transition_grid.loc[i]/np.sum(self.transition_grid.loc[i])
        print('ok_3')        
        return self.transition_grid
    
    def entropy_edge(self,dfc,max_gridID):
        self.input_df = dfc

        c=max_gridID
        c=int(c+1)
        edge_pass= np.zeros((c,c))
        for i in range(len(self.input_df)-1):# len=55945
            if (self.input_df.iloc[i]['traceid'] == self.input_df.iloc[i + 1]['traceid']) & (self.input_df.iloc[i]['gridID'] != self.input_df.iloc[i + 1]['gridID']):
                edge_pass[int(self.input_df.iloc[i]['gridID'])][int(self.input_df.iloc[i+1]['gridID'])] = edge_pass[int(self.input_df.iloc[i]['gridID'])][int(self.input_df.iloc[i+1]['gridID'])] +1

        return edge_pass
    
def calculate_entropy_sum(num_grid,y_list,x_list):
    
    addition = 0
    prob = np.zeros(np.size(y_list))
    for i in range(np.size(y_list)):
        addition = addition +num_grid[y_list[i]][x_list[i]]
    if addition ==0 :
        for i in range(np.size(y_list)):
            prob[i] = 1/np.size(y_list)
    else:
        for i in range(np.size(y_list)):
            prob[i] = num_grid[y_list[i]][x_list[i]]/addition
    
    
    sum=0
    for i in range(np.size(y_list)):
        if (prob[i] !=0):
            p=np.log2(prob[i] )*prob[i]
            sum= sum - p
    
    return sum

def calculate_exposing_probability(num_grid,y_list,x_list):
    temp_memory =np.zeros(np.size(y_list))
    temp_counter=0
    for i in range(np.size(y_list)):  
        temp_memory[i] = num_grid[y_list[i]][x_list[i]]
    temp_max = np.amax(temp_memory)
    for i in range(np.size(y_list)): 
        if temp_memory[i]==temp_max:
            temp_counter=temp_counter+1
    
#    return 1/temp_counter
    return temp_counter/np.size(y_list)

def calculate_DLS_algorithm(num_grid,yreal,xreal,k):
    m=500
    (y,x) = num_grid.shape
    #    print(num_grid[yreal][xreal])
    num_grid_row = np.reshape(num_grid,x*y)
    row_grid_sorted_index = np.argsort(num_grid_row)
    real_loc_row_index= x*yreal+xreal

    real_index = np.where(row_grid_sorted_index==real_loc_row_index)#returs a tuple
    
    l1=(real_index[0]-k)
    l2=(real_index[0]+k+1)
    c = real_index[0]
    #index_list = row_grid_sorted_index[l1[0]:l2[0]] 
    index_list =list()
    index_list.extend(row_grid_sorted_index[l1[0]:c[0]])
    index_list.extend(row_grid_sorted_index[(c[0]+1):l2[0]])
    
    
    index_combinations=list()
    for i in range(m):
        index_combinations.append(random.sample(index_list,k-1))
#    index_combinations = list(itertools.combinations(index_list,k-1))
    #    print(num_grid_row[index_list])
    for i in range(len(index_combinations)):
        index_combinations[i] = list(index_combinations[i])
    for i in range(len(index_combinations)):
        index_combinations[i].append(row_grid_sorted_index[c[0]])
        
    
    entropy = np.zeros(len(index_combinations))
    
    for i in range(len(index_combinations)):
        normal_prob=np.zeros(k)
#        print(num_grid_row[index_combinations[i]])
        for j in range(k):
            normal_prob[j] = num_grid_row[index_combinations[i][j]]/sum(num_grid_row[index_combinations[i]])
        total=0
        for j in range(k):
            if ( normal_prob[j]!=0):
                total = total-np.log2(normal_prob[j])*normal_prob[j]
        entropy[i]=total
    return np.max(entropy)
    
def calculate_DLS_algorithm_coordinate_returned(num_grid,yreal,xreal,k):
    (y,x) = num_grid.shape
    num_grid_row = np.reshape(num_grid,x*y)
    row_grid_sorted_index = np.argsort(num_grid_row)
    real_loc_row_index= x*yreal+xreal
    real_index = np.where(row_grid_sorted_index==real_loc_row_index)#returs a tuple
    l1=(real_index[0]-k)
    l2=(real_index[0]+k+1)
    c = real_index[0]
    #index_list = row_grid_sorted_index[l1[0]:l2[0]]
    index_list =list()
    index_list.extend(row_grid_sorted_index[l1[0]:c[0]])
    index_list.extend(row_grid_sorted_index[(c[0]+1):l2[0]])
    index_combinations=list()
    for i in range(m):
        index_combinations.append(random.sample(index_list,k-1))
    #index_combinations = list(itertools.combinations(index_list,k-1))
    #    print(num_grid_row[index_list])
    for i in range(len(index_combinations)):
        index_combinations[i] = list(index_combinations[i])
    for i in range(len(index_combinations)):
        index_combinations[i].append(row_grid_sorted_index[c[0]])
    
    entropy = np.zeros(len(index_combinations))
    
    for i in range(len(index_combinations)):
        normal_prob=np.zeros(k)
    #        print(num_grid_row[index_combinations[i]])
        for j in range(k):
            normal_prob[j] = num_grid_row[index_combinations[i][j]]/sum(num_grid_row[index_combinations[i]])
        total=0
        for j in range(k):
            if ( normal_prob[j]!=0):
                total = total-np.log2(normal_prob[j])*normal_prob[j]
        
        
        entropy[i]=total
    
    max_value = np.max(entropy)
    max_value_index = np.argmax(entropy)
    temp= np.array(index_combinations[max_value_index]) # 返回最大熵的元素的索引值
    y_list=np.zeros(len(temp))
    x_list=np.zeros(len(temp))
    
    y_list=np.floor(temp/x)
    y_list=y_list.astype(int)
    x_list=temp%x
    x_list=x_list.astype(int)
    return y_list, x_list
    
def edge_entropy_antiDLS(num_grid,num_edge,loc1_y_coo,loc1_x_coo,loc2_y_coo,loc2_x_coo):
    
    (y,x) = num_grid.shape

    loc1_gridIDs = x*loc1_y_coo+loc1_x_coo
    
    loc2_gridIDs = x*loc2_y_coo+loc2_x_coo
    EdgeProb = np.zeros((len(loc1_gridIDs),len(loc2_gridIDs)))
    probability = np.zeros(len(loc2_gridIDs))
    CellProb = np.zeros(len(loc1_gridIDs))
    
    for i in range(len(loc1_gridIDs)):
        CellProb[i]= num_grid[loc1_y_coo[i]][loc1_x_coo[i]]
    #sum of entropies is never zero
    CellProb = CellProb/(np.sum(CellProb))
    
    
    for i in range(len(loc1_gridIDs)):
        EdgeSum=np.zeros(len(loc2_gridIDs))
        for j in range(len(loc2_gridIDs)):
            EdgeSum[i]= EdgeSum[i] + num_edge[loc1_gridIDs[i]][loc2_gridIDs[j]] 
        
        for j in range(len(loc2_gridIDs)):  
            if EdgeSum[i]!=0:

                EdgeProb[i][j]= (num_edge[loc1_gridIDs[i]][loc2_gridIDs[j]]/EdgeSum[i])*CellProb[i]
    
    for j in range(len(loc2_gridIDs)): 
        probability[j] = np.sum(EdgeProb[:][j])
    
    entropy=0
    for j in  range(len(loc2_gridIDs)):
        if (probability[j]!=0):
            entropy = entropy-np.log2(probability[j])*probability[j]
    
    return entropy


def new_dls(num_grid,num_edge,loc1_gridIDs,loc2_gridIDs):

    weight_sum=np.zeros(len(loc2_gridIDs))
    for i in range(len(loc1_gridIDs)):
        for j in range(len(loc1_gridIDs)):
            weight_sum[i]= weight_sum[i] + num_edge[loc1_gridIDs[j]][loc2_gridIDs[i]]
    
    probability = weight_sum/np.sum(weight_sum)
    #            print(probability)
    entropys=0
    for i in range(len(probability)):
        if (probability[i]!=0):
            entropys = entropys-np.log2(probability[i])*probability[i]
    return entropys
    
if __name__ == '__main__':        
     
#    df = pd.read_pickle(r'C:\Users\user\Desktop\Python_raw_files\forty_files.pickle')
    df = pd.read_pickle(r'C:\Users\HP\Desktop\Study\pickle_date\SampleCode\zhangli_df2.pickle')
    np.set_printoptions(threshold=np.inf)
    # print (df.head)
#    bj_coordinates=[39.8,40.05,116.2,116.55] #original
    bj_coordinates=[39.8979, 39.9070, 116.38000000000001, 116.39200000000001]
#    bj_resolution=[.0089, .012] #corresponds to one Km * 1km 
#    bj_resolution=[.000089*5, .00012*5] #corresponds to one 2m * 2m
    bj_resolution=[.000089, .00012] #corresponds to one 10m * 10m    
#    zoom = 11    
    #grid_id=y*range_Y+x
    range_Y = np.ceil((bj_coordinates[1]-bj_coordinates[0])/bj_resolution[0])#103
    range_X = np.ceil((bj_coordinates[3]-bj_coordinates[2])/bj_resolution[1])#101
    range_Y = int(range_Y)
    range_X = int(range_X)
    print(range_X,range_Y)
    max_gridID = range_X*range_Y+range_X
    df=filter_area(df,bj_coordinates)
#    plot_user_locations(df,bj_coordinates,zoom,bj_resolution)
#   选取0：46616作为训练集，46617：55944作为测试集
    select_Y =  46616   
    chosen_grid=grid_generation(1,range_Y,range_X,)
    df = chosen_grid.add_gridID(df,bj_coordinates,bj_resolution)
    df=df.reset_index(drop=True)#重置索引
#   选取0：46616作为训练集，46617：55944作为测试集
    df_training = df[0:46617]
    df_test = df[46617:]
    df_test=df_test.reset_index(drop=True)#重置索引
    num_grid = chosen_grid.entropy_numerical_grid(df)
    print('start')
    transition_probability_grid = chosen_grid.transition_probability_grid(df_training)
#    np.save('C:/Users/HP/Desktop/Study/pickle_date/cache_operation/transition_probability_grid.npy',transition_probability_grid)#saveTP矩阵
    np.save('C:/Users/HP/Desktop/Study/pickle_date/cache_operation/num_grid.npy',num_grid)     
    np.save('C:/Users/HP/Desktop/Study/pickle_date/cache_operation/df_training.npy',df_training) 
    np.save('C:/Users/HP/Desktop/Study/pickle_date/cache_operation/df_test.npy',df_test) #save ueser 测试集        
#    num_edge = chosen_grid.entropy_edge(df,max_gridID)#predicated on gridID
    print('over')
    #*****************************************************
#    num_grid_p= num_grid/(np.sum(num_grid))
    #**************************************************
    

    
 #   Calculating the Entropy based result of the Dummy scheme
#=============================================================================
#     result = np.zeros((2,31))
#
# #    nomalized_num_grid=num_grid/(np.sum(num_grid))
#     for k in range(2,31):
#         result[0][k]=np.log2(k)
#
#     for k in range(2,31):
#         summary=np.zeros(1000)
#         print(k)
#         for i in range(1000):
#             y_random_list = np.random.randint(0,103,size=k)#it is exclusive of 103
#             x_random_list = np.random.randint(0,101,size=k)
#             summary[i]=calculate_entropy_sum(num_grid,y_random_list,x_random_list)
#         result[1][k]=np.mean(summary)
#
#     plt.plot(range(2,31),result[1][2:31],'r^',label='Baseline')
#     plt.xlabel('The Number of Dummy Locations (k)')
#     plt.ylabel('Entropy')
#     plt.legend()
#     plt.axis(range(2,31))
#     plt.grid(True)
#     plt.legend()
#
#     pickle_out=open(r'C:\Users\user\Desktop\Python_raw_files\baseline_entropy.pickle','wb')
#     pickle.dump(result[1][2:31],pickle_out)
#     pickle_out.close()
##    plt.legend([,],loc=0)#loc=0 finds the best location

#
# =============================================================================
    #Probability of exposing real location
# =============================================================================
#     result = np.zeros((2,31))
#     trials = 5000
#
#     for k in range(2,31):
#         result[0][k]=1/k
#
#     for k in range(2,31):
#         summary=np.zeros(trials)
#         print(k)
#         for i in range(trials):
#             y_random_list = np.random.randint(0,103,size=k)#it is exclusive of 103
#             x_random_list = np.random.randint(0,101,size=k)
#
#             summary[i]=calculate_exposing_probability(num_grid,y_random_list,x_random_list)
# #        if k==4:
# #            print(summary)
#         result[1][k]=np.mean(summary)
#
#     plt.plot(range(2,31),result[0][2:31],'g>', label='Optimal')
#     plt.plot(range(2,31),result[1][2:31],'r^', label='Baseline')
#
#
#     plt.xlabel('The Number of Dummy Locations (k)')
#     plt.ylabel('Probability of exposing real location')
#     plt.legend()
#     plt.axis(range(2,31))
#     plt.grid(True)
# =============================================================================


#    Edge entropy of baseline algorithm
# =============================================================================
# trials = 2000
#
# for k in range(2,31):
# #for k in range(2,4):
#     summary=np.zeros(trials)
#     print(k)
#     for i in range(trials):
#
#         while(True):
#             loc1_y_coo=np.random.randint(0, range_Y, size=k)
#             loc1_x_coo=np.random.randint(0, range_X, size=k)
#             loc2_y_coo=np.random.randint(0, range_Y, size=k)
#             loc2_x_coo=np.random.randint(0, range_X, size=k)
#
#             idreal =  range_Y*loc1_y_coo[0] + loc1_x_coo[0]
#             idreal2 = range_Y*loc2_y_coo[0] + loc2_x_coo[0]
#
#             if (num_edge[idreal][idreal2]!=0)>0:
#                 break
#
#         summary[i]=edge_entropy_antiDLS(num_grid,num_edge,loc1_y_coo,loc1_x_coo,loc2_y_coo,loc2_x_coo)
#
#     result[1][k]=np.average(summary)
#     print(result[1][k])
#
# plt.plot(range(2,31),result[0][2:31],'g>', label='Optimal')
# plt.plot(range(2,31),result[1][2:31],'r^', label='Baseline')
#
#
# plt.xlabel('The Number of Dummy Locations (k)')
# plt.ylabel('Probability of exposing real location')
# plt.legend()
# plt.axis(range(2,31))
# plt.grid(True)
# =============================================================================



#    DLS algorithm
# =============================================================================
#     result = np.zeros((2,31))
#
#     for k in range(2,31):
#         result[0][k]=np.log2(k)
#
#     for k in range(2,31):
#         summary=np.zeros(1000)
#         print(k)
#         for i in range(1000):
# #            y_random_list = np.random.randint(0,103,size=k)#it is exclusive of 103
# #            x_random_list = np.random.randint(0,101,size=k)
#             while True:
#                 y_random_list=np.random.randint(0,103)
#                 x_random_list=np.random.randint(0,101)
#                 if num_grid[y_random_list][x_random_list]!=0:
#                     break
#
#             summary[i]=calculate_DLS_algorithm(num_grid,y_random_list,x_random_list,k)
#         result[1][k]=np.mean(summary)
#
#     plt.plot(range(2,31),result[0][2:31],'g>',label='Optimal')
#     plt.plot(range(2,31),result[1][2:31],'r^',label='DLS')
#     plt.xlabel('The Number of Dummy Locations (k)')
#     plt.ylabel('Entropy')
# #    plt.axis(range(2,31))
#     plt.grid(True)
#     plt.legend()#loc=0 finds the best location
#
# #    pickle_out=open(r'C:\Users\user\Desktop\Python_raw_files\optimal.pickle','wb')
# #    pickle.dump(result[0][2:31],pickle_out)
# #    pickle_out.close()
# #
# #    pickle_out=open(r'C:\Users\user\Desktop\Python_raw_files\DLS.pickle','wb')
# #    pickle.dump(result[1][2:31],pickle_out)
# #    pickle_out.close()
# #
# #    pickle_in = open(r'C:\Users\user\Desktop\Python_raw_files\DLS.pickle','rb')
# #    pickle.load(pickle_in)
# =============================================================================





#   Edge entropy of DLS algorithm
# =============================================================================
#     result = np.zeros((2,31))
#     trials=1000
#     m=500
#     for k in range(2,31):
#         result[0][k]=np.log2(k)
#
#     for k in range(2,31):
#         summary=np.zeros(trials)
#         print(k)
#         for i in range(trials):
#             while(True):
#                 yreal=np.random.randint(0,range_Y)
#                 xreal=np.random.randint(0,range_X)
#                 idreal =  range_Y*yreal + xreal
#                 neighbors = np.where(num_edge[idreal][:]!=0)[0]
#                 neighbors=list(neighbors)
#                 if len(neighbors)>0:
#                     break
#
#             idreal2 = random.sample(neighbors,1)
#             idreal2=idreal2[0]
#             yreal2 = np.floor(idreal2/range_Y)
#             xreal2 = idreal2%range_Y
#
#             (loc1_y_coo,loc1_x_coo)=calculate_DLS_algorithm_coordinate_returned(num_grid,yreal,xreal,k)
#             (loc2_y_coo,loc2_x_coo)=calculate_DLS_algorithm_coordinate_returned(num_grid,yreal2,xreal2,k)
#
#             summary[i]=edge_entropy_antiDLS(num_grid,num_edge,loc1_y_coo,loc1_x_coo,loc2_y_coo,loc2_x_coo)
#
#         result[1][k]=np.average(summary)
#         print(result[1][k])
#
#     plt.plot(range(2,31),result[0][2:31],'g>',label='Optimal')
#     plt.plot(range(2,31),result[1][2:31],'r^',label='DLS')
#     plt.xlabel('The Number of Dummy Locations (k)')
#     plt.ylabel('Edge Entropy')
#  #    plt.axis(range(2,31))
#     plt.grid(True)
#     plt.legend()#loc=0 finds the best location
#
#     pickle_out=open(r'C:\Users\user\Desktop\PrivacyPaper_NewMetric_PythonFiles\DLS_Transition_entropy2.pickle','wb')
#     pickle.dump(result[1][2:31],pickle_out)
#     pickle_out.close()
# =============================================================================
    
    
    
    
    
   
    
#    Edge entropy of new algorithm
# =============================================================================
#     m=500
#
#     result = np.zeros((2,31))
#     trials=1000
#
#     for k in range(2,31):
#         result[0][k]=np.log2(k)
#
#     for k in range(2,31):
#         summary=np.zeros(trials)
#         for i in range(trials):
#             while(True):
#                 yreal=np.random.randint(0,range_Y)
#                 xreal=np.random.randint(0,range_X)
#                 idreal =  range_Y*yreal + xreal
#                 neighbors = np.where(num_edge[idreal][:]!=0)[0]
#                 neighbors=list(neighbors)
#                 if len(neighbors)>0:
#                     break
#
#             idreal2 = random.sample(neighbors,1)
#             idreal2=idreal2[0]
#             yreal2 = np.floor(idreal2/range_Y)
#             xreal2 = idreal2%range_Y
#
#
#             (loc1_y_coo,loc1_x_coo)=calculate_DLS_algorithm_coordinate_returned(num_grid,yreal,xreal,k)
#             (loc2_y_coo,loc2_x_coo)=calculate_DLS_algorithm_coordinate_returned(num_grid,yreal2,xreal2,4*k)
#
#             loc1_id = loc1_y_coo*range_Y+loc1_x_coo
#             loc2_id = loc2_y_coo*range_Y+loc2_x_coo
#
#             for j in range(len(loc2_y_coo)) :
#                 if(loc2_id[j]==idreal2):
#                     loc2_id=np.delete(loc2_id,j)
#
#
#             combinations=list()
#             for j in range(m):
#                 combinations.append(random.sample(set(loc2_id),k-1))
#
#             for j in range(len(combinations)):
#                 combinations[j].append(idreal2)
#
#             entropy = np.zeros(len(combinations))
#
#             for j in range(len(combinations)):
#                 entropy[j]=new_dls(num_grid,num_edge,loc1_id,combinations[j])
#
#
#             summary[i]=np.max(entropy)
#     #        print(np.max(entropy))
#         result[1][k]=np.average(summary)
#         print(result[1][k])
#
#     pickle_out=open(r'C:\Users\user\Desktop\Python_raw_files\New_algorithm_4k_m500.pickle','wb')
#     pickle.dump(result[1][2:31],pickle_out)
#     pickle_out.close()
# =============================================================================
    
    
    
    
    
    