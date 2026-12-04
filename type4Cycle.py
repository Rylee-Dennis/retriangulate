import sys
import regina
import csv
import ast
import pachner_node

from tracking import twoThreeTracking
from tracking import threeTwoTracking
from tracking import findFace
from tracking import findFace_sig
from tracking import findEdge


file = []
filename = '/Users/ryleedennis/Documents/Code/7/S3/7cycles_4_pruneS3.csv' 
with open(filename, mode='r', newline='') as f:
    csv_reader = csv.reader(f)
    #file = list(csv_reader)
    for row in csv_reader:
        data = ast.literal_eval(row[0])
        file.append(data)
    

### bin_1 is 2-3, 2-3, 3-2, 3-2
bin_1 = []
### bin_2 is 2-3, 3-2, 2-3, 3-2
bin_2 = []

### sort the length 4 cycles by type
for j in range(len(file)):
    loop = file[j]
    if loop[0][0] == loop[2][0]:
        bin_2.append(j)
    else:
        bin_1.append(j)

print("size of bin_1:", len(bin_1))
print("size of bin_2:", len(bin_2))

### Find relabeling info for edges and faces as cycle is traversed
### Process is sorted by bins, created above
BIG_LIST = []
BAD_LIST = []
for n in range(len(file)):
    if  n in bin_1:
        info = []
        small_list = []
        loop = file[n]
        ##### This cycle is length 4 and goes 2-3, 2-3, 3-2, 3-2
        ### STEP 1
        f_1 = findFace_sig(loop[0], loop[1])
        if len(f_1) > 1:
                print("SYMMETRY MISSED", n)
                info = []
                small_list = []
        else:
            T = Triangulation3.fromIsoSig(loop[0])
            Renum = twoThreeTracking( T.triangle(f_1[0]) )
            iso = T.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[1]))
            if len(iso) != 1:
                BAD_LIST.append((loop[1], n))
            if Renum is None:
                # 2-3 move not valid on triangle number f.
                print("ERROR")
            else:
                N = Triangulation3.isoSigDetail(T)
                S = Triangulation3.fromIsoSig(loop[0])
                F = S.face(2, f_1[0])
                embed_0 = F.embedding(0)
                embed_1 = F.embedding(1)
                if N[0] == loop[1]:
                    info.append(loop[0])
                    info.append(N[0])
                    info.append('face:')
                    info.append( f_1[0])
                    info.append('tets:')
                    info.append( ( embed_0.simplex().index(),  embed_1.simplex().index() ) )
                    info.append('edge relabel:')
                    info.append(Renum[0])
                    info.append('face relabel:')
                    info.append(Renum[1])
                    info.append(N[1])
                    small_list.append(info)
                    info = []
            ### STEP 2
            T_1 = Triangulation3(T)
            f_2 = findFace(T_1, loop[2])
            if len(f_2) > 1:
                print("SYMMETRY MISSED 2", n)
                info = []
                small_list = []
            else:
                T_1 = Triangulation3(T)
                Renum_1 = twoThreeTracking( T_1.triangle(f_2[0]))
                iso_1 = T_1.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[2]))
                if len(iso_1) != 1:
                    BAD_LIST.append((loop[2], n))
                if Renum_1 is None:
                    # 2-3 move not valid on triangle number f.
                    print("ERROR")
                else:
                    N_1 = Triangulation3.isoSigDetail(T_1)
                    S_1 = Triangulation3(T)
                    F_1 = S_1.face(2, f_2[0])
                    embed_0_1 = F_1.embedding(0)
                    embed_1_1 = F_1.embedding(1)
                    if N_1[0] == loop[2]:
                            info.append(loop[1])
                            info.append(N_1[0])
                            info.append('face:')
                            info.append( f_2[0])
                            info.append('tets:')
                            info.append( ( embed_0_1.simplex().index(), embed_1_1.simplex().index() ) )
                            info.append('edge relabel:')
                            info.append(Renum_1[0])
                            info.append('face relabel:')
                            info.append(Renum_1[1])
                            info.append(N_1[1])
                            small_list.append(info)
                            info = []
                ### STEP 3
                T_2 = Triangulation3(T_1)
                e_3 = findEdge(T_2, loop[3])
                if len(e_3) > 1:
                    print("SYMMETRY MISSED 3", n)
                    info = []
                    small_list = []
                else:
                    T_2 = Triangulation3(T_1)
                    Renum_2 = threeTwoTracking( T_2.edge(e_3[0]))
                    iso_2 = T_2.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[3]))
                    if len(iso_2) != 1:
                        BAD_LIST.append((loop[3], n))                    
                    if Renum_2 is None:
                        # 2-3 move not valid on triangle number f.
                        print("ERROR")
                    else:
                        N_2 = Triangulation3.isoSigDetail(T_2)
                        S_2 = Triangulation3(T_1)
                        F_2 = S_2.face(1, e_3[0])
                        embed_0_2 = F_2.embedding(0)
                        embed_1_2 = F_2.embedding(1)
                        embed_2_2 = F_2.embedding(2)
                        if N_2[0] == loop[3]:
                            info.append(loop[2]  )
                            info.append(N_2[0])
                            info.append('edge:')
                            info.append( e_3[0])
                            info.append('tets:')
                            info.append( ( embed_0_2.simplex().index(), embed_1_2.simplex().index(), embed_2_2.simplex().index() ) )
                            # info.append(embed_1_2.simplex().index())
                            # info.append(embed_2_2.simplex().index())
                            info.append('edge relabel:')
                            info.append(Renum_2[0])
                            info.append('face relabel:')
                            info.append(Renum_2[1])
                            info.append(N_2[1])
                            small_list.append(info)
                            info = []
                    ### STEP 4
                    T_3 = Triangulation3(T_2)
                    e_4 = findEdge(T_3, loop[0])
                    if len(e_4) > 1:
                        print("SYMMETRY MISSED 4", n)
                        info = []
                        small_list = []
                    else:
                        T_3 = Triangulation3(T_2)
                        Renum_3 = threeTwoTracking( T_3.edge(e_4[0]))
                        iso_3 = T_3.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[0]))
                        if len(iso_3) != 1:
                            BAD_LIST.append((loop[0], n))
                        if Renum_3 is None:
                            # 2-3 move not valid on triangle number f.
                            print("ERROR")
                        else:
                            N_3 = Triangulation3.isoSigDetail(T_3)
                            S_3 = Triangulation3(T_2)
                            F_3 = S_3.face(1, e_4[0])
                            embed_0_3 = F_3.embedding(0)
                            embed_1_3 = F_3.embedding(1)
                            embed_2_3 = F_3.embedding(2)
                            if N_3[0] == loop[0]:
                                info.append(loop[3])
                                info.append(N_3[0])
                                info.append('edge:')
                                info.append( e_4[0])
                                info.append('tets:')
                                info.append( ( embed_0_3.simplex().index(), embed_1_3.simplex().index(), embed_2_3.simplex().index() ))
                                # info.append(embed_1_3.simplex().index())
                                # info.append(embed_2_3.simplex().index())
                                info.append('edge relabel:')
                                info.append(Renum_3[0])
                                info.append('face relabel:')
                                info.append(Renum_3[1])
                                info.append(N_3[1])
                                BIG_LIST.append(small_list[0])
                                BIG_LIST.append(small_list[1])
                                BIG_LIST.append(small_list[2])
                                BIG_LIST.append(info)
                                BIG_LIST.append('  ')
                                info = []
                                small_list = []
    else:
        ## n in bin_2:
        # This goes 2-3, 3-2, 2-3, 3-2
        info = []
        small_list = []
        loop = file[n]
        ### STEP 1
        f_1 = findFace_sig(loop[0], loop[1])
        if len(f_1) > 1:
                print("SYMMETRY MISSED", n)
                info = []
                small_list = []
        else:
            T = Triangulation3.fromIsoSig(loop[0])
            Renum = twoThreeTracking( T.triangle(f_1[0]) )
            iso = T.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[1]))
            if len(iso) != 1:
                BAD_LIST.append((loop[1], n))
            if Renum is None:
                # 2-3 move not valid on triangle number f.
                print("ERROR")
            else:
                N = Triangulation3.isoSigDetail(T)
                S = Triangulation3.fromIsoSig(loop[0])
                F = S.face(2, f_1[0])
                embed_0 = F.embedding(0)
                embed_1 = F.embedding(1)
                if N[0] == loop[1]:
                    info.append(loop[0])
                    info.append(N[0])
                    info.append('face:')
                    info.append( f_1[0])
                    info.append('tets:')
                    info.append( (embed_0.simplex().index() , embed_1.simplex().index() ))
                    info.append('edge relabel:')
                    info.append(Renum[0])
                    info.append('face relabel:')
                    info.append(Renum[1])
                    info.append(N[1])
                    small_list.append(info)
                    info = []
            ### STEP 2
            T_1 = Triangulation3(T)
            e_2 = findEdge(T_1, loop[2])
            if len(e_2) > 1:
                print("SYMMETRY MISSED 2", n)
                info = []
                small_list = []
            else:
                T_1 = Triangulation3(T)
                Renum_1 = threeTwoTracking( T_1.edge(e_2[0]))
                iso_1 = T_1.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[2]))
                if len(iso_1) != 1:
                    BAD_LIST.append((loop[2], n))
                if Renum_1 is None:
                    # 3-2 move not valid on edge number e.
                    print("ERROR")
                else:
                    N_1 = Triangulation3.isoSigDetail(T_1)
                    S_1 = Triangulation3(T)
                    F_1 = S_1.face(1, e_2[0])
                    embed_0_1 = F_1.embedding(0)
                    embed_1_1 = F_1.embedding(1)
                    embed_2_1 = F_1.embedding(2)
                    if N_1[0] == loop[2]:
                        info.append(loop[1])
                        info.append(N_1[0])
                        info.append('edge:')
                        info.append( e_2[0])
                        info.append('tets:')
                        info.append( ( embed_0_1.simplex().index(), embed_1_1.simplex().index(), embed_2_1.simplex().index() ) )
                        # info.append( embed_1_1.simplex().index())
                        # info.append(embed_2_1.simplex().index())
                        info.append('edge relabel:')
                        info.append(Renum_1[0])
                        info.append('face relabel:')
                        info.append(Renum_1[1])
                        info.append(N_1[1])
                        small_list.append(info)
                        info = []
                ### STEP 3
                T_2 = Triangulation3(T_1)
                f_3 = findFace(T_2, loop[3])
                if len(f_3) > 1:
                    print("SYMMETRY MISSED 3", n)
                    info = []
                    small_list = []
                else:
                    T_2 = Triangulation3(T_1)
                    iso_2 = T_2.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[3]))
                    if len(iso_2) != 1:
                        BAD_LIST.append((loop[3], n))
                    Renum_2 = twoThreeTracking( T_2.triangle(f_3[0]))
                    if Renum_2 is None:
                        # 2-3 move not valid on triangle number f.
                        print("ERROR")
                    else:
                        N_2 = Triangulation3.isoSigDetail(T_2)
                        S_2 = Triangulation3(T_1)
                        F_2 = S_2.face(2, f_3[0])
                        embed_0_2 = F_2.embedding(0)
                        embed_1_2 = F_2.embedding(1)
                        if N_2[0] == loop[3]:
                            info.append(loop[2]  )
                            info.append(N_2[0])
                            info.append('face:')
                            info.append( f_3[0])
                            info.append('tets:')
                            info.append( (embed_0_2.simplex().index(), embed_1_2.simplex().index()) )
                            # info.append(embed_0_2.simplex().index())
                            # info.append(embed_1_2.simplex().index())
                            # info.append('NA')
                            info.append('edge relabel:')
                            info.append(Renum_2[0])
                            info.append('face relabel:')
                            info.append(Renum_2[1])
                            info.append(N_2[1])
                            small_list.append(info)
                            info = []
                    ### STEP 4
                    T_3 = Triangulation3(T_2)
                    e_4 = findEdge(T_3, loop[0])
                    if len(e_4) > 1:
                        print("SYMMETRY MISSED 4", n)
                        info = []
                        small_list = []
                    else:
                        T_3 = Triangulation3(T_2)
                        Renum_3 = threeTwoTracking( T_3.edge(e_4[0]))
                        iso_3 = T_2.findAllIsomorphisms(Triangulation3.fromIsoSig(loop[0]))
                        if len(iso_3) != 1:
                            BAD_LIST.append((loop[0], n))
                        if Renum_3 is None:
                            # 3-2 move not valid on triangle number f.
                            print("ERROR")
                        else:
                            N_3 = Triangulation3.isoSigDetail(T_3)
                            S_3 = Triangulation3(T_2)
                            F_3 = S_3.face(1, e_4[0])
                            embed_0_3 = F_3.embedding(0)
                            embed_1_3 = F_3.embedding(1)
                            embed_2_3 = F_3.embedding(2)
                            if N_3[0] == loop[0]:
                                info.append(loop[3])
                                info.append(N_3[0])
                                info.append('edge:')
                                info.append( e_4[0])
                                info.append('tets:')
                                info.append( ( embed_0_3.simplex().index(), embed_1_3.simplex().index(), embed_2_3.simplex().index() ) )
                                # info.append(embed_1_3.simplex().index())
                                # info.append(embed_2_3.simplex().index())
                                info.append('edge relabel:')
                                info.append(Renum_3[0])
                                info.append('face relabel:')
                                info.append(Renum_3[1])
                                info.append(N_3[1])
                                BIG_LIST.append(small_list[0])
                                BIG_LIST.append(small_list[1])
                                BIG_LIST.append(small_list[2])
                                BIG_LIST.append(info)
                                BIG_LIST.append('  ')
                                info = []
                                small_list = []


# print(BIG_LIST[0])
# print(BIG_LIST[1])
# print(BIG_LIST[2])

with open('7cycleType_4_pruneS3_isoCHK.csv', 'w', newline='') as h:  
   writer = csv.writer(h)
   for item in BAD_LIST:
       writer.writerow([item])         



# ##### This cycle is length 4 and goes 2-3, 2-3, 3-2, 3-2
# f_1 = findFace(loop[0], loop[1])
# if len(f_1) > 1:
#         print("SYMMETRY MISSED")
# else:
#     T = Triangulation3.fromIsoSig(loop[0])
#     Renum = twoThreeTracking( T.triangle(f_1[0]) )
#     if Renum is None:
#         # 2-3 move not valid on triangle number f.
#         print("ERROR")
#     else:
#         N = Triangulation3.isoSigDetail(T)
#         S = Triangulation3.fromIsoSig(loop[0])
#         F = S.face(2, f_1[0])
#         embed_0 = F.embedding(0)
#         embed_1 = F.embedding(1)
#         if N[0] == loop[1]:
#             print(loop[0], "face:",f_1[0], "tet_1:", embed_0.simplex().index(), "tet_2:",embed_1.simplex().index(), 
#                   "edge relabel:", Renum[0], "face relabel:", Renum[1], N)
#             T_1 = Triangulation3(T)
#             f_2 = findFace(T_1, loop[2])
#             if len(f_2) > 1:
#                 print("SYMMETRY MISSED")
#             else:
#                 T_1 = Triangulation3(T)
#                 Renum_1 = twoThreeTracking( T_1.triangle(f_2[0]))
#                 if Renum_1 is None:
#                     # 2-3 move not valid on triangle number f.
#                     print("ERROR")
#                 else:
#                     N_1 = Triangulation3.isoSigDetail(T_1)
#                     S_1 = Triangulation3(T)
#                     F_1 = S_1.face(2, f_2[0])
#                     embed_0_1 = F_1.embedding(0)
#                     embed_1_1 = F_1.embedding(1)
#                     if N_1[0] == loop[2]:
#                             print(loop[1], "face:",f_2[0], "tet_1:", embed_0_1.simplex().index(), "tet_2:",embed_1_1.simplex().index(), 
#                                   "edge relabel:", Renum_1[0], "face relabel:", Renum_1[1], N_1)
#                             T_2 = Triangulation3(T_1)
#                             e_3 = findEdge(T_2, loop[3])
#                             if len(e_3) > 1:
#                                 print("SYMMETRY MISSED")
#                             else:
#                                 T_2 = Triangulation3(T_1)
#                                 # print(T_2.faces(2))
#                                 # print(T_2.faces(1))
#                                 Renum_2 = threeTwoTracking( T_2.edge(e_3[0]))
#                                 if Renum_2 is None:
#                                     # 2-3 move not valid on triangle number f.
#                                     print("ERROR")
#                                 else:
#                                     N_2 = Triangulation3.isoSigDetail(T_2)
#                                     S_2 = Triangulation3(T_1)
#                                     F_2 = S_2.face(1, e_3[0])
#                                     embed_0_2 = F_2.embedding(0)
#                                     embed_1_2 = F_2.embedding(1)
#                                     embed_2_2 = F_2.embedding(2)
#                                     if N_2[0] == loop[3]:
#                                         print(loop[2], "edge:", e_3[0], "tet_1:", embed_0_2.simplex().index(), 
#                                               "tet_2:",embed_1_2.simplex().index(), "tet_3:",embed_2_2.simplex().index(), 
#                                               "edge relabel:", Renum_2[0], "face relabel:", Renum_2[1], N_2)
#                                         T_3 = Triangulation3(T_2)
#                                         e_4 = findEdge(T_3, loop[0])
#                                         if len(e_4) > 1:
#                                             print("SYMMETRY MISSED")
#                                         else:
#                                             T_3 = Triangulation3(T_2)
#                                             Renum_3 = threeTwoTracking( T_3.edge(e_4[0]))
#                                             if Renum_3 is None:
#                                                 # 2-3 move not valid on triangle number f.
#                                                 print("ERROR")
#                                             else:
#                                                 N_3 = Triangulation3.isoSigDetail(T_3)
#                                                 S_3 = Triangulation3(T_2)
#                                                 F_3 = S_3.face(1, e_4[0])
#                                                 embed_0_3 = F_3.embedding(0)
#                                                 embed_1_3 = F_3.embedding(1)
#                                                 embed_2_3 = F_3.embedding(2)
#                                                 if N_3[0] == loop[0]:
#                                                     print(loop[3], "edge:", e_4[0], "tet_1:", embed_0_3.simplex().index(), 
#                                                           "tet_2:",embed_1_3.simplex().index(), "tet_3:",embed_2_3.simplex().index(), 
#                                                           "edge relabel:", Renum_3[0], "face relabel:", Renum_3[1], N_3)
                                        
                                        
# ##### This cycle is length 4 and goes 2-3, 3-2, 2-3, 3-2
# f_1 = findFace(loop[0], loop[1])
# if len(f_1) > 1:
#         print("SYMMETRY MISSED")
# else:
#     T = Triangulation3.fromIsoSig(loop[0])
#     Renum = twoThreeTracking( T.triangle(f_1[0]) )
#     if Renum is None:
#         # 2-3 move not valid on triangle number f.
#         print("ERROR")
#     else:
#         N = Triangulation3.isoSigDetail(T)
#         S = Triangulation3.fromIsoSig(loop[0])
#         F = S.face(2, f_1[0])
#         embed_0 = F.embedding(0)
#         embed_1 = F.embedding(1)
#         if N[0] == loop[1]:
#             print(loop[0], "face:",f_1[0], "tet_1:", embed_0.simplex().index(), "tet_2:",embed_1.simplex().index(), 
#                   "edge relabel:", Renum[0], "face relabel:", Renum[1], N)
#             T_1 = Triangulation3(T)
#             e_2 = findEdge(T_1, loop[2])
#             if len(e_2) > 1:
#                 print("SYMMETRY MISSED")
#                 print(e_2)
#             else:
#                 T_1 = Triangulation3(T)
#                 Renum_1 = threeTwoTracking( T_1.edge(e_2[0]))
#                 if Renum_1 is None:
#                     # 3-2 move not valid on edge number e.
#                     print("ERROR")
#                 else:
#                     N_1 = Triangulation3.isoSigDetail(T_1)
#                     S_1 = Triangulation3(T)
#                     F_1 = S_1.face(1, e_2[0])
#                     embed_0_1 = F_1.embedding(0)
#                     embed_1_1 = F_1.embedding(1)
#                     embed_1_2 = F_1.embedding(2)
#                     if N_1[0] == loop[2]:
#                             print(loop[1], "edge:",e_2[0], "tet_1:", embed_0_1.simplex().index(), 
#                                   "tet_2:",embed_1_1.simplex().index(), "tet_:",embed_1_2.simplex().index(), 
#                                   "edge relabel:", Renum_1[0], "face relabel:", Renum_1[1], N_1)
#                             T_2 = Triangulation3(T_1)
#                             f_3 = findFace(T_2, loop[3])
#                             if len(f_3) > 1:
#                                 print("SYMMETRY MISSED")
#                             else:
#                                 T_2 = Triangulation3(T_1)
#                                 Renum_2 = twoThreeTracking( T_2.triangle(f_3[0]))
#                                 if Renum_2 is None:
#                                     # 2-3 move not valid on triangle number f.
#                                     print("ERROR")
#                                 else:
#                                     N_2 = Triangulation3.isoSigDetail(T_2)
#                                     S_2 = Triangulation3(T_1)
#                                     F_2 = S_2.face(2, f_3[0])
#                                     embed_0_2 = F_2.embedding(0)
#                                     embed_1_2 = F_2.embedding(1)
#                                     if N_2[0] == loop[3]:
#                                         print(loop[2], "face:", f_3[0], "tet_1:", embed_0_2.simplex().index(), 
#                                               "tet_2:",embed_1_2.simplex().index(), "edge relabel:", Renum_2[0], 
#                                               "face relabel:", Renum_2[1], N_2)
#                                         T_3 = Triangulation3(T_2)
#                                         e_4 = findEdge(T_3, loop[0])
#                                         if len(e_4) > 1:
#                                             print("SYMMETRY MISSED")
#                                         else:
#                                             T_3 = Triangulation3(T_2)
#                                             Renum_3 = threeTwoTracking( T_3.edge(e_4[0]))
#                                             if Renum_3 is None:
#                                                 # 3-2 move not valid on edge number e.
#                                                 print("ERROR")
#                                             else:
#                                                 N_3 = Triangulation3.isoSigDetail(T_3)
#                                                 S_3 = Triangulation3(T_2)
#                                                 F_3 = S_3.face(1, e_4[0])
#                                                 embed_0_3 = F_3.embedding(0)
#                                                 embed_1_3 = F_3.embedding(1)
#                                                 embed_2_3 = F_3.embedding(2)
#                                                 if N_3[0] == loop[0]:
#                                                     print(loop[3], "edge:", e_4[0], "tet_1:", embed_0_3.simplex().index(), 
#                                                           "tet_2:",embed_1_3.simplex().index(), "tet_3:",embed_2_3.simplex().index(), 
#                                                           "edge relabel:", Renum_3[0], "face relabel:", Renum_3[1], N_3)
                                        
